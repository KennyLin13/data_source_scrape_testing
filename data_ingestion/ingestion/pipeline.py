"""The collection loop. Knows nothing about any specific source."""
import logging
from dataclasses import dataclass

from ingestion import registry
from ingestion.http_client import HttpClient

log = logging.getLogger(__name__)
MAX_STALLED_PAGES = 3   # pages in a row that are empty or repeat this run's reviews


class PaginationError(Exception):
    """Paging is not moving forward."""


@dataclass
class Result:
    source: str
    target: str
    view: str = ""
    pages: int = 0
    new_records: int = 0
    stopped_because: str = ""
    error: str = ""


def collect_target(source, target, client, store, max_pages, result):
    """Collect one target page by page, saving each page as it arrives."""
    known = store.known_ids(source.name, target)
    can_stop_early = source.newest_first and store.history_complete(source.name, target, source.view)
    # Stays False if this run is interrupted, so the next run looks for the gap.
    store.set_history_complete(source.name, target, source.view, False)

    seen_this_run, stalled_pages = set(), 0
    request = source.first_request(target)
    while True:
        response = client.fetch(request)
        page = {r.record_id: r for r in source.parse_records(response, target)}
        following = source.next_request(response, request, target)
        result.pages += 1

        new = [r for record_id, r in page.items() if record_id not in known and record_id not in seen_this_run]
        store.save(source.name, target, new)
        result.new_records += len(new)
        log.info("%s/%s page %d: %d reviews, %d new", source.name, target, result.pages, len(page), len(new))

        if following is None:
            result.stopped_because = "reached the end"
            break
        if page and can_stop_early and page.keys() <= known:
            result.stopped_because = "caught up with earlier run"
            break
        stalled_pages = stalled_pages + 1 if page.keys() <= seen_this_run else 0
        if stalled_pages == MAX_STALLED_PAGES:
            raise PaginationError(f"{MAX_STALLED_PAGES} pages in a row were empty or repeats")
        if max_pages and result.pages >= max_pages:
            result.stopped_because = "max_pages reached"
            return
        seen_this_run |= page.keys()
        request = following
    store.set_history_complete(source.name, target, source.view, True)


def run_jobs(jobs, store, make_client=HttpClient) -> list[Result]:
    """Run every enabled job. One failing target never stops the others."""
    results = []
    for job in jobs:
        if not job.enabled:
            log.info("skipping disabled job: %s", job.source)
            continue
        source = registry.create(job.source, job.options, job.businesses)
        client = make_client(job.settings)
        for target in job.targets:
            result = Result(job.source, target, source.view)
            try:
                collect_target(source, target, client, store, job.settings.max_pages, result)
            except Exception as error:
                result.error = f"{type(error).__name__}: {error}"
                log.exception("%s/%s failed", job.source, target)
            results.append(result)
    return results
