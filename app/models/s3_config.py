"""
S3 Configuration data model.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class S3Config:
    """Configuration for AWS S3 storage."""
    
    aws_access_key_id: str
    aws_secret_access_key: str
    aws_region: str = 'eu-south-1'
    s3_bucket_name: str = ''
    s3_path_prefix: str = 'newsletters/'
    
    def __post_init__(self):
        """Validate configuration after initialization."""
        if not self.aws_access_key_id:
            raise ValueError("AWS Access Key ID is required")
        if not self.aws_secret_access_key:
            raise ValueError("AWS Secret Access Key is required")
        if not self.s3_bucket_name:
            raise ValueError("S3 Bucket Name is required")
        
        # Ensure path prefix ends with /
        if self.s3_path_prefix and not self.s3_path_prefix.endswith('/'):
            self.s3_path_prefix += '/'
