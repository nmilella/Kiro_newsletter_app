from dataclasses import dataclass
from typing import Optional


@dataclass
class APISource:
    """Represents a news API source configuration."""
    id: int
    name: str
    api_url: str
    api_key: Optional[str]
    enabled: bool
    is_custom: bool
