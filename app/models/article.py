from dataclasses import dataclass
from datetime import datetime
from typing import List


@dataclass
class Article:
    """Represents a news article fetched from an API."""
    title: str
    description: str
    url: str
    source: str
    published_at: datetime
    topics: List[str]
    relevance_score: float = 0.0
