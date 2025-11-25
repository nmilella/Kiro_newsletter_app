from dataclasses import dataclass
from typing import List, Dict


@dataclass
class EmailResult:
    """Represents the result of an email distribution operation."""
    total_recipients: int
    successful: int
    failed: int
    failed_addresses: List[str]
    error_messages: Dict[str, str]
