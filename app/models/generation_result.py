from dataclasses import dataclass
from typing import Optional
from app.models.email_result import EmailResult


@dataclass
class GenerationResult:
    """Represents the result of a newsletter generation operation."""
    success: bool
    pdf_path: Optional[str]
    article_count: int
    email_result: Optional[EmailResult]
    error_message: Optional[str]
