"""Shared HTTP behaviour: rate limiting, retries, robots.txt. Used by every source."""
import logging
import time
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import requests

from ingestion.config import Settings
from ingestion.source import Request

log = logging.getLogger(__name__)
RETRY_STATUSES = {429, 500, 502, 503, 504}


class FetchError(Exception):
    """The request failed and retrying did not help."""
    def __init__(self, message, status=None):
        super().__init__(message)
        self.status = status


class AccessDenied(FetchError):
    """The site refused us. We stop; we never try to get around a block."""


class HttpClient:
    def __init__(self, settings: Settings, session=None, sleep=time.sleep, clock=time.monotonic):
        self.settings = settings
        self.session = session or requests.Session()
        self._sleep, self._clock = sleep, clock
        self._last_request: dict[str, float] = {}
        self._robots: dict[str, RobotFileParser] = {}

    def fetch(self, request: Request):
        if self.settings.respect_robots:
            self._check_robots(request)
        return self._send(request)

    def _send(self, request):
        s = self.settings
        for attempt in range(s.max_retries + 1):
            self._wait_for_turn(request.url)
            wait = s.backoff_seconds * 2 ** attempt
            try:
                response = self.session.get(
                    request.url, params=request.params, timeout=s.timeout_seconds,
                    headers={"User-Agent": s.user_agent, **request.headers})
            except (requests.ConnectionError, requests.Timeout) as error:
                problem = type(error).__name__
            else:
                status = response.status_code
                if status in (401, 403):
                    raise AccessDenied(f"HTTP {status} from {request.url}", status)
                if status not in RETRY_STATUSES:
                    if status >= 400:
                        raise FetchError(f"HTTP {status} from {request.url}: {response.text[:150]}", status)
                    return response
                problem = f"HTTP {status}"
                retry_after = response.headers.get("Retry-After", "")
                if retry_after.isdigit():
                    wait = max(wait, int(retry_after))
            if attempt == s.max_retries:
                break
            if wait > s.max_wait_seconds:
                raise FetchError(f"{problem} from {request.url}; required wait of {wait}s is too long")
            log.warning("%s from %s, retrying in %ss", problem, request.url, wait)
            self._sleep(wait)
        raise FetchError(f"{problem} from {request.url} after {s.max_retries + 1} attempts")

    def _wait_for_turn(self, url):
        host = urlsplit(url).netloc
        if host in self._last_request:
            remaining = self.settings.min_interval_seconds - (self._clock() - self._last_request[host])
            if remaining > 0:
                self._sleep(remaining)
        self._last_request[host] = self._clock()

    def _check_robots(self, request):
        parts = urlsplit(request.url)
        base = f"{parts.scheme}://{parts.netloc}"
        if base not in self._robots:
            parser = RobotFileParser()
            try:
                parser.parse(self._send(Request(f"{base}/robots.txt")).text.splitlines())
            except FetchError as error:
                if error.status is None:
                    raise              # server trouble: do not assume we are allowed
                parser.parse([])       # 4xx means no restrictions (RFC 9309)
            self._robots[base] = parser
        url = requests.Request("GET", request.url, params=request.params).prepare().url
        if not self._robots[base].can_fetch(self.settings.user_agent, url):
            raise AccessDenied(f"robots.txt disallows {url}")
