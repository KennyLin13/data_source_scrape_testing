# core/base.py
from abc import ABC, abstractmethod
from dataclasses import dataclass, asdict, field
from typing import Iterator, Optional

@dataclass
class Review:
    source: str
    entity_id: str          # app id / company domain / subreddit-thread
    rating: Optional[float]
    text: str
    timestamp: Optional[str]    # ISO8601; normalize in transform layer
    author: Optional[str] = None
    extra: dict = field(default_factory=dict)
    def row(self): return asdict(self)

class BaseReviewSource(ABC):
    name: str
    @abstractmethod
    def fetch(self, target: str, limit: int = 100) -> Iterator[Review]: ...