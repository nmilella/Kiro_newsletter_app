"""
S3 Upload Service for uploading generated PDFs to AWS S3.
"""

import os
from pathlib import Path
from typing import Optional
import boto3
from botocore.exceptions import ClientError, NoCredentialsError

from app.models.s3_config import S3Config
from app.utils.logger import get_logger


logger = get_logger(__name__)


class S3UploadService:
    """Service for uploading files to AWS S3."""
    
    def __init__(self, s3_config: Optional[S3Config] = None):
        """
        Initialize the S3 upload service.
        
        Args:
            s3_config: S3 configuration object with AWS credentials
        """
        self.s3_config = s3_config
        self.s3_client = None
        
        if s3_config:
            self._initialize_client()
    
    def _initialize_client(self):
        """Initialize the S3 client with credentials."""
        try:
            self.s3_client = boto3.client(
                's3',
                aws_access_key_id=self.s3_config.aws_access_key_id,
                aws_secret_access_key=self.s3_config.aws_secret_access_key,
                region_name=self.s3_config.aws_region
            )
            logger.info(f"S3 client initialized for region: {self.s3_config.aws_region}")
        except Exception as e:
            logger.error(f"Failed to initialize S3 client: {str(e)}")
            raise
    
    def upload_pdf(self, pdf_path: str) -> bool:
        """
        Upload a PDF file to S3.
        
        Args:
            pdf_path: Local path to the PDF file
            
        Returns:
            bool: True if upload successful, False otherwise
        """
        if not self.s3_client:
            logger.error("S3 client not initialized")
            return False
        
        if not os.path.exists(pdf_path):
            logger.error(f"PDF file not found: {pdf_path}")
            return False
        
        try:
            # Get filename from path
            filename = Path(pdf_path).name
            
            # Construct S3 key (path in bucket)
            s3_key = f"{self.s3_config.s3_path_prefix}{filename}"
            
            logger.info(f"Uploading {filename} to s3://{self.s3_config.s3_bucket_name}/{s3_key}")
            
            # Upload file
            self.s3_client.upload_file(
                pdf_path,
                self.s3_config.s3_bucket_name,
                s3_key,
                ExtraArgs={
                    'ContentType': 'application/pdf',
                    'ServerSideEncryption': 'AES256'  # Enable server-side encryption
                }
            )
            
            logger.info(f"Successfully uploaded {filename} to S3")
            return True
            
        except NoCredentialsError:
            logger.error("AWS credentials not found or invalid")
            return False
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            logger.error(f"S3 upload failed - {error_code}: {error_message}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error during S3 upload: {str(e)}", exc_info=True)
            return False
    
    def test_connection(self) -> tuple[bool, Optional[str]]:
        """
        Test the S3 connection and bucket access.
        
        Returns:
            tuple: (success: bool, error_message: Optional[str])
        """
        if not self.s3_client:
            return False, "S3 client not initialized"
        
        try:
            # Try to head the bucket to verify access
            self.s3_client.head_bucket(Bucket=self.s3_config.s3_bucket_name)
            logger.info(f"Successfully connected to S3 bucket: {self.s3_config.s3_bucket_name}")
            return True, None
            
        except NoCredentialsError:
            error_msg = "AWS credentials not found or invalid"
            logger.error(error_msg)
            return False, error_msg
        except ClientError as e:
            error_code = e.response['Error']['Code']
            
            if error_code == '404':
                error_msg = f"Bucket '{self.s3_config.s3_bucket_name}' does not exist"
            elif error_code == '403':
                error_msg = f"Access denied to bucket '{self.s3_config.s3_bucket_name}'"
            else:
                error_msg = f"S3 error - {error_code}: {e.response['Error']['Message']}"
            
            logger.error(error_msg)
            return False, error_msg
        except Exception as e:
            error_msg = f"Unexpected error: {str(e)}"
            logger.error(error_msg, exc_info=True)
            return False, error_msg
    
    def get_s3_url(self, pdf_filename: str) -> str:
        """
        Get the S3 URL for a PDF file.
        
        Args:
            pdf_filename: Name of the PDF file
            
        Returns:
            str: S3 URL
        """
        s3_key = f"{self.s3_config.s3_path_prefix}{pdf_filename}"
        return f"s3://{self.s3_config.s3_bucket_name}/{s3_key}"
    
    def get_https_url(self, pdf_filename: str) -> str:
        """
        Get the HTTPS URL for a PDF file.
        
        Args:
            pdf_filename: Name of the PDF file
            
        Returns:
            str: HTTPS URL
        """
        s3_key = f"{self.s3_config.s3_path_prefix}{pdf_filename}"
        return f"https://{self.s3_config.s3_bucket_name}.s3.{self.s3_config.aws_region}.amazonaws.com/{s3_key}"
