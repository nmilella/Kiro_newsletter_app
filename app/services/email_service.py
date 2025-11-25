"""Email Distribution Service for sending newsletters."""

import os
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from pathlib import Path
from typing import List
from datetime import datetime

from app.models.smtp_config import SMTPConfig
from app.models.email_result import EmailResult
from app.utils.logger import get_logger


logger = get_logger(__name__)


class EmailDistributionService:
    """Service for distributing newsletter PDFs via email."""
    
    def __init__(self):
        """Initialize the email distribution service."""
        pass
    
    def send_newsletter(self, pdf_path: str, recipients: List[str], smtp_config: SMTPConfig) -> EmailResult:
        """
        Send newsletter PDF to all recipients.
        
        Args:
            pdf_path: Path to the PDF file to send
            recipients: List of recipient email addresses
            smtp_config: SMTP configuration for sending emails
            
        Returns:
            EmailResult with success/failure details for each recipient
        """
        total_recipients = len(recipients)
        successful = 0
        failed = 0
        failed_addresses = []
        error_messages = {}
        
        logger.info(f"Starting email distribution to {total_recipients} recipients")
        
        # Verify PDF exists
        if not os.path.exists(pdf_path):
            error_msg = f"PDF file not found: {pdf_path}"
            logger.error(error_msg)
            return EmailResult(
                total_recipients=total_recipients,
                successful=0,
                failed=total_recipients,
                failed_addresses=recipients,
                error_messages={addr: error_msg for addr in recipients}
            )
        
        # Send to each recipient
        for recipient in recipients:
            try:
                # Create email message
                message = self._create_email_message(pdf_path, recipient)
                
                # Send email
                success = self._send_single_email(message, smtp_config)
                
                if success:
                    successful += 1
                    logger.info(f"Successfully sent newsletter to {recipient}")
                else:
                    failed += 1
                    failed_addresses.append(recipient)
                    error_messages[recipient] = "Failed to send email"
                    logger.warning(f"Failed to send newsletter to {recipient}")
                    
            except Exception as e:
                failed += 1
                failed_addresses.append(recipient)
                error_messages[recipient] = str(e)
                logger.error(f"Error sending to {recipient}: {str(e)}")
        
        logger.info(f"Email distribution complete: {successful} successful, {failed} failed")
        
        return EmailResult(
            total_recipients=total_recipients,
            successful=successful,
            failed=failed,
            failed_addresses=failed_addresses,
            error_messages=error_messages
        )

    def _create_email_message(self, pdf_path: str, recipient: str) -> MIMEMultipart:
        """
        Create email message with PDF attachment.
        
        Args:
            pdf_path: Path to the PDF file
            recipient: Recipient email address
            
        Returns:
            MIMEMultipart email message object
        """
        # Create message container
        message = MIMEMultipart()
        
        # Extract date from filename or use current date
        date_str = datetime.now().strftime('%B %d, %Y')
        
        # Set email headers
        message['Subject'] = f'AXA Italy Weekly Newsletter - {date_str}'
        message['To'] = recipient
        
        # Create email body
        body_text = f"""
Dear Colleague,

Please find attached the AXA Italy Weekly Newsletter for {date_str}.

This newsletter contains curated news articles on topics relevant to our business and industry.

Best regards,
AXA Italy Internal Communications
"""
        
        # Attach body text
        message.attach(MIMEText(body_text, 'plain'))
        
        # Attach PDF file
        try:
            with open(pdf_path, 'rb') as pdf_file:
                pdf_attachment = MIMEApplication(pdf_file.read(), _subtype='pdf')
                pdf_filename = os.path.basename(pdf_path)
                pdf_attachment.add_header('Content-Disposition', 'attachment', filename=pdf_filename)
                message.attach(pdf_attachment)
        except Exception as e:
            logger.error(f"Error attaching PDF: {str(e)}")
            raise
        
        return message
    
    def _send_single_email(self, message: MIMEMultipart, smtp_config: SMTPConfig) -> bool:
        """
        Send single email via SMTP.
        
        Args:
            message: MIMEMultipart email message
            smtp_config: SMTP configuration
            
        Returns:
            True if email was sent successfully, False otherwise
        """
        try:
            # Set From header
            message['From'] = smtp_config.username
            
            # Connect to SMTP server
            with smtplib.SMTP(smtp_config.host, smtp_config.port, timeout=30) as server:
                # Enable TLS encryption
                server.starttls()
                
                # Login to SMTP server
                server.login(smtp_config.username, smtp_config.password)
                
                # Send email
                server.send_message(message)
                
            return True
            
        except smtplib.SMTPAuthenticationError as e:
            logger.error(f"SMTP authentication failed: {str(e)}")
            return False
            
        except smtplib.SMTPConnectError as e:
            logger.error(f"SMTP connection failed: {str(e)}")
            return False
            
        except smtplib.SMTPRecipientsRefused as e:
            logger.error(f"Recipient refused: {str(e)}")
            return False
            
        except smtplib.SMTPException as e:
            logger.error(f"SMTP error: {str(e)}")
            return False
            
        except Exception as e:
            logger.error(f"Unexpected error sending email: {str(e)}")
            return False
