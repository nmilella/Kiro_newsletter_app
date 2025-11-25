"""
Newsletter Generation Service for orchestrating the complete newsletter workflow.
Coordinates news fetching, PDF generation, and email distribution.
"""

import os
from datetime import datetime
from typing import Optional

from app.services.news_service import NewsAggregationService
from app.services.pdf_service import PDFGenerationService
from app.services.email_service import EmailDistributionService
from app.services.s3_service import S3UploadService
from app.services.config_service import ConfigurationService
from app.models.generation_result import GenerationResult
from app.database.db_manager import get_db_manager
from app.utils.logger import get_logger


logger = get_logger(__name__)


class NewsletterGenerationService:
    """Service for orchestrating the complete newsletter generation workflow."""
    
    def __init__(self):
        """Initialize the newsletter generation service."""
        self.news_service = NewsAggregationService()
        self.email_service = EmailDistributionService()
        self.config_service = ConfigurationService()
        self.db_manager = get_db_manager()
        
        # PDF service will be initialized with configured path during generation
        self.pdf_service = None
    
    def generate(self) -> GenerationResult:
        """
        Orchestrate the complete newsletter generation workflow.
        
        This method:
        1. Fetches news using NewsAggregationService
        2. Generates PDF using PDFGenerationService
        3. Sends emails using EmailDistributionService (if enabled)
        4. Logs generation history to database
        5. Returns GenerationResult with success status and details
        
        Returns:
            GenerationResult: Result object with success status and details
        """
        logger.info("Starting newsletter generation workflow")
        
        try:
            # Step 1: Get configuration
            macro_arguments = self.config_service.get_all_macro_arguments()
            api_sources = self.config_service.get_enabled_api_sources()
            auto_email_enabled = self.config_service.get_auto_email_enabled()
            max_articles = self.config_service.get_max_articles_per_newsletter()
            local_storage_enabled = self.config_service.get_local_storage_enabled()
            local_storage_path = self.config_service.get_local_storage_path()
            
            logger.info(f"Configuration: {len(macro_arguments)} macro arguments, "
                       f"{len(api_sources)} API sources, auto_email={auto_email_enabled}, "
                       f"max_articles={max_articles}, local_storage={local_storage_enabled}, "
                       f"local_path={local_storage_path}")
            
            # Validate configuration
            if not macro_arguments:
                error_msg = "No macro arguments configured"
                logger.error(error_msg)
                self._log_generation_history(None, 0, False, 0, 'failed', error_msg)
                return GenerationResult(
                    success=False,
                    pdf_path=None,
                    article_count=0,
                    email_result=None,
                    error_message=error_msg
                )
            
            if not api_sources:
                error_msg = "No API sources enabled"
                logger.error(error_msg)
                self._log_generation_history(None, 0, False, 0, 'failed', error_msg)
                return GenerationResult(
                    success=False,
                    pdf_path=None,
                    article_count=0,
                    email_result=None,
                    error_message=error_msg
                )
            
            # Step 2: Fetch news articles
            logger.info("Fetching news articles...")
            articles = self.news_service.fetch_news(macro_arguments, api_sources)
            
            # Limit articles to configured maximum
            if len(articles) > max_articles:
                logger.info(f"Limiting articles from {len(articles)} to top {max_articles}")
                articles = articles[:max_articles]
            
            article_count = len(articles)
            logger.info(f"Using {article_count} articles for newsletter")
            
            if article_count == 0:
                error_msg = "No articles fetched from APIs"
                logger.warning(error_msg)
                self._log_generation_history(None, 0, False, 0, 'failed', error_msg)
                return GenerationResult(
                    success=False,
                    pdf_path=None,
                    article_count=0,
                    email_result=None,
                    error_message=error_msg
                )
            
            # Step 3: Generate PDF (if local storage enabled or S3 enabled)
            pdf_path = None
            s3_upload_enabled = self.config_service.get_s3_upload_enabled()
            
            if local_storage_enabled or s3_upload_enabled:
                logger.info("Generating PDF newsletter...")
                
                # Initialize PDF service with configured path
                from app.services.pdf_service import PDFGenerationService
                self.pdf_service = PDFGenerationService(output_path=local_storage_path)
                
                pdf_path = self.pdf_service.generate_newsletter(articles)
                
                if local_storage_enabled:
                    logger.info(f"PDF saved locally: {pdf_path}")
                else:
                    logger.info(f"PDF generated temporarily for S3 upload: {pdf_path}")
            else:
                logger.warning("Both local storage and S3 upload are disabled, skipping PDF generation")
                error_msg = "PDF generation skipped: both local storage and S3 upload are disabled"
                self._log_generation_history(None, article_count, False, 0, 'failed', error_msg)
                return GenerationResult(
                    success=False,
                    pdf_path=None,
                    article_count=article_count,
                    email_result=None,
                    error_message=error_msg
                )
            
            # Step 3.5: Upload to S3 (if enabled)
            s3_upload_success = False
            
            if s3_upload_enabled and pdf_path:
                logger.info("S3 upload is enabled, uploading PDF...")
                s3_config = self.config_service.get_s3_config()
                
                if s3_config:
                    try:
                        s3_service = S3UploadService(s3_config)
                        s3_upload_success = s3_service.upload_pdf(pdf_path)
                        
                        if s3_upload_success:
                            s3_url = s3_service.get_s3_url(pdf_path.split('/')[-1])
                            logger.info(f"PDF uploaded to S3: {s3_url}")
                        else:
                            logger.warning("S3 upload failed, continuing with local PDF only")
                    except Exception as e:
                        logger.error(f"S3 upload error: {str(e)}", exc_info=True)
                        logger.warning("Continuing with local PDF only")
                else:
                    logger.warning("S3 upload enabled but configuration not found")
            else:
                logger.info("S3 upload is disabled")
            
            # Step 3.6: Clean up temporary PDF if local storage is disabled
            if not local_storage_enabled and pdf_path and os.path.exists(pdf_path):
                try:
                    os.remove(pdf_path)
                    logger.info(f"Temporary PDF removed: {pdf_path}")
                    pdf_path = None  # Clear path since file was deleted
                except Exception as e:
                    logger.warning(f"Failed to remove temporary PDF: {str(e)}")
            
            # Step 4: Send emails (if enabled)
            email_result = None
            email_sent = False
            email_count = 0
            
            if auto_email_enabled:
                logger.info("Auto-email is enabled, sending emails...")
                
                # Get recipients
                recipients = self.config_service.get_all_emails()
                
                if not recipients:
                    logger.warning("No recipients configured, skipping email sending")
                else:
                    # Get SMTP configuration
                    smtp_config = self.config_service.get_smtp_config()
                    
                    if not smtp_config:
                        logger.warning("SMTP not configured, skipping email sending")
                    else:
                        # Send emails
                        email_result = self.email_service.send_newsletter(
                            pdf_path, recipients, smtp_config
                        )
                        email_sent = True
                        email_count = email_result.successful
                        
                        logger.info(f"Email distribution complete: {email_result.successful} successful, "
                                  f"{email_result.failed} failed")
            else:
                logger.info("Auto-email is disabled, skipping email sending")
            
            # Step 5: Log generation history
            status = 'success'
            if email_sent and email_result and email_result.failed > 0:
                status = 'partial'  # Some emails failed
            
            self._log_generation_history(
                pdf_path, article_count, email_sent, email_count, status, None
            )
            
            logger.info("Newsletter generation workflow completed successfully")
            
            return GenerationResult(
                success=True,
                pdf_path=pdf_path,
                article_count=article_count,
                email_result=email_result,
                error_message=None
            )
            
        except Exception as e:
            error_msg = f"Unexpected error during newsletter generation: {str(e)}"
            logger.error(error_msg, exc_info=True)
            
            self._log_generation_history(None, 0, False, 0, 'failed', error_msg)
            
            return GenerationResult(
                success=False,
                pdf_path=None,
                article_count=0,
                email_result=None,
                error_message=error_msg
            )
    
    def _log_generation_history(
        self,
        pdf_filename: Optional[str],
        article_count: int,
        email_sent: bool,
        email_count: int,
        status: str,
        error_message: Optional[str]
    ) -> None:
        """
        Log generation history to the database.
        
        Args:
            pdf_filename: Path to the generated PDF (or None if failed)
            article_count: Number of articles in the newsletter
            email_sent: Whether emails were sent
            email_count: Number of successful email deliveries
            status: Generation status ('success', 'partial', 'failed')
            error_message: Error message if generation failed
        """
        try:
            # Use empty string if pdf_filename is None (for failed generations)
            filename = pdf_filename if pdf_filename is not None else ""
            
            query = """
                INSERT INTO generation_history 
                (pdf_filename, article_count, email_sent, email_count, status, error_message)
                VALUES (?, ?, ?, ?, ?, ?)
            """
            self.db_manager.execute_insert(
                query,
                (filename, article_count, 1 if email_sent else 0, email_count, status, error_message)
            )
            logger.info(f"Generation history logged: status={status}")
        except Exception as e:
            logger.error(f"Failed to log generation history: {str(e)}")
