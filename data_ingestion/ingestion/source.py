"""The contract every source implements. This is the only part a new source writes."""
from abc import ABC, abstractmethod
from dataclasses import dataclass, field


class LayoutChanged(Exception):
    """The response no longer has the structure this source expects."""


@dataclass(frozen=True)
class Request:
    url: str
    params: dict = field(default_factory=dict)
    headers: dict = field(default_factory=dict)


@dataclass
class RawRecord:
    record_id: str   # the source's own review ID, used to skip duplicates
    payload: dict    # the untouched review; cleaning happens in step 4


class BaseSource(ABC):
    name: str = ""

    # True if reviews arrive newest first. Lets later runs stop as soon as they
    # reach reviews already collected.
    newest_first: bool = False

    # Which slice of the reviews this job reads. Progress is tracked per view,
    # so "latest" and "low_rated" jobs on one business don't confuse each other.
    view: str = "latest"

    def __init__(self, options=None, businesses=None):
        self.options = options or {}         # the job's [jobs.options]
        self.businesses = businesses or {}   # this source's [businesses.<source>] table

    @abstractmethod
    def first_request(self, target: str) -> Request:
        """Where to start for one target (a store, merchant, product...)."""

    @abstractmethod
    def parse_records(self, response, target: str) -> list[RawRecord]:
        """Pull the reviews out of one response. Raise LayoutChanged if the
        expected structure is missing, rather than returning an empty list."""

    @abstractmethod
    def next_request(self, response, request: Request, target: str) -> Request | None:
        """The next page (page number, cursor, next URL...), or None at the end."""
