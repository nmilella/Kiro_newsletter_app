from dataclasses import dataclass


@dataclass
class SMTPConfig:
    """Represents SMTP server configuration for email sending."""
    host: str
    port: int
    username: str
    password: str  # Decrypted in memory only
