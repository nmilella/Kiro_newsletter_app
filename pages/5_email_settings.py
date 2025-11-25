"""
Email Settings configuration page for the Weekly Newsletter System.
Allows admins to configure SMTP settings and enable/disable automatic email sending.
"""

import streamlit as st
import logging
import sys
from pathlib import Path
from typing import Tuple
import smtplib

# Add app directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.config_service import ConfigurationService
from app.models.smtp_config import SMTPConfig


logger = logging.getLogger(__name__)


def validate_smtp_connection(smtp_config: SMTPConfig) -> Tuple[bool, str]:
    """
    Validate SMTP connection by attempting to connect and authenticate.
    
    Args:
        smtp_config: SMTP configuration to validate
        
    Returns:
        Tuple of (success: bool, message: str)
    """
    try:
        # Connect to SMTP server
        with smtplib.SMTP(smtp_config.host, smtp_config.port, timeout=10) as server:
            # Enable TLS encryption
            server.starttls()
            
            # Login to SMTP server
            server.login(smtp_config.username, smtp_config.password)
            
        return True, "✅ SMTP connection successful!"
        
    except smtplib.SMTPAuthenticationError as e:
        return False, f"❌ Authentication failed: Invalid username or password"
        
    except smtplib.SMTPConnectError as e:
        return False, f"❌ Connection failed: Unable to connect to {smtp_config.host}:{smtp_config.port}"
        
    except smtplib.SMTPException as e:
        return False, f"❌ SMTP error: {str(e)}"
        
    except Exception as e:
        return False, f"❌ Unexpected error: {str(e)}"


def main():
    """Main email settings configuration page."""
    st.set_page_config(
        page_title="Email Settings - Newsletter System",
        page_icon="⚙️",
        layout="wide"
    )
    
    # Page header
    st.markdown(
        '<div style="font-size: 2rem; color: #00008F; font-weight: bold; margin-bottom: 1rem;">⚙️ Email Settings</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        "Configure SMTP settings for email delivery and control automatic email sending."
    )
    
    st.markdown("---")
    
    # Initialize configuration service
    config_service = ConfigurationService()
    
    # Automatic Email Sending Toggle Section
    st.subheader("📧 Automatic Email Sending")
    
    # Get current state
    current_auto_email_enabled = config_service.get_auto_email_enabled()
    
    # Display toggle
    auto_email_enabled = st.toggle(
        "Enable automatic email sending",
        value=current_auto_email_enabled,
        help="When enabled, newsletters will be automatically emailed to the mailing list after generation"
    )
    
    # Update if changed
    if auto_email_enabled != current_auto_email_enabled:
        success = config_service.set_auto_email_enabled(auto_email_enabled)
        if success:
            if auto_email_enabled:
                st.success("✅ Automatic email sending enabled")
            else:
                st.info("ℹ️ Automatic email sending disabled - newsletters will only be saved as PDFs")
            st.rerun()
        else:
            st.error("❌ Failed to update automatic email setting")
    
    # Display current status
    if auto_email_enabled:
        st.info("📤 Newsletters will be automatically emailed to the mailing list after generation")
    else:
        st.warning("📁 Newsletters will only be saved as PDFs (no emails will be sent)")
    
    st.markdown("---")
    
    # SMTP Configuration Section
    st.subheader("🔧 SMTP Configuration")
    
    st.markdown("""
    Configure your SMTP server settings to enable email delivery. 
    These credentials will be used to send newsletters to the mailing list.
    """)
    
    # Load existing SMTP configuration
    existing_smtp_config = config_service.get_smtp_config()
    
    # Create form for SMTP settings
    with st.form("smtp_config_form"):
        col1, col2 = st.columns(2)
        
        with col1:
            smtp_host = st.text_input(
                "SMTP Host",
                value=existing_smtp_config.host if existing_smtp_config else "",
                placeholder="e.g., smtp.gmail.com",
                help="The hostname of your SMTP server"
            )
            
            smtp_username = st.text_input(
                "SMTP Username",
                value=existing_smtp_config.username if existing_smtp_config else "",
                placeholder="e.g., your-email@company.com",
                help="Your SMTP username (usually your email address)"
            )
        
        with col2:
            smtp_port = st.number_input(
                "SMTP Port",
                min_value=1,
                max_value=65535,
                value=existing_smtp_config.port if existing_smtp_config else 587,
                help="The port number for your SMTP server (usually 587 for TLS)"
            )
            
            smtp_password = st.text_input(
                "SMTP Password",
                type="password",
                value="",
                placeholder="Enter password",
                help="Your SMTP password (will be encrypted before storage)"
            )
        
        st.markdown("<br>", unsafe_allow_html=True)
        
        # Form submission buttons
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col2:
            validate_button = st.form_submit_button(
                "🔍 Test Connection",
                use_container_width=True,
                help="Test the SMTP connection without saving"
            )
        
        with col3:
            save_button = st.form_submit_button(
                "💾 Save Settings",
                type="primary",
                use_container_width=True
            )
    
    # Handle form submission
    if validate_button or save_button:
        # Validate inputs
        if not smtp_host or not smtp_host.strip():
            st.error("❌ SMTP host is required")
        elif not smtp_username or not smtp_username.strip():
            st.error("❌ SMTP username is required")
        elif smtp_port < 1 or smtp_port > 65535:
            st.error("❌ SMTP port must be between 1 and 65535")
        else:
            # Use existing password if not provided
            password_to_use = smtp_password if smtp_password else (
                existing_smtp_config.password if existing_smtp_config else ""
            )
            
            if not password_to_use:
                st.error("❌ SMTP password is required")
            else:
                # Create SMTP config object
                smtp_config = SMTPConfig(
                    host=smtp_host.strip(),
                    port=smtp_port,
                    username=smtp_username.strip(),
                    password=password_to_use
                )
                
                if validate_button:
                    # Test connection
                    with st.spinner("🔄 Testing SMTP connection..."):
                        success, message = validate_smtp_connection(smtp_config)
                    
                    if success:
                        st.success(message)
                    else:
                        st.error(message)
                
                elif save_button:
                    # Validate connection before saving
                    with st.spinner("🔄 Validating SMTP connection..."):
                        success, message = validate_smtp_connection(smtp_config)
                    
                    if success:
                        # Save configuration
                        save_success = config_service.save_smtp_config(smtp_config)
                        
                        if save_success:
                            st.success("✅ SMTP settings saved successfully!")
                            st.info("🔒 Password has been encrypted and stored securely")
                            st.rerun()
                        else:
                            st.error("❌ Failed to save SMTP settings")
                    else:
                        st.error(message)
                        st.warning("⚠️ Settings not saved due to connection failure")
    
    # Display current configuration status
    if existing_smtp_config:
        st.markdown("---")
        st.subheader("📋 Current Configuration")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("SMTP Host", existing_smtp_config.host)
        
        with col2:
            st.metric("SMTP Port", existing_smtp_config.port)
        
        with col3:
            st.metric("Username", existing_smtp_config.username)
        
        st.info("🔒 Password is encrypted and stored securely")
    else:
        st.markdown("---")
        st.info("ℹ️ No SMTP configuration saved yet. Please configure SMTP settings above to enable email delivery.")
    
    st.markdown("---")
    
    # Information section
    st.subheader("ℹ️ About Email Settings")
    
    with st.expander("What is automatic email sending?"):
        st.markdown("""
        **Automatic email sending** controls whether newsletters are distributed via email after generation.
        
        **When enabled:**
        - Newsletters are automatically sent to all addresses in the mailing list
        - PDFs are also saved locally for archival purposes
        - Email delivery status is logged for each recipient
        
        **When disabled:**
        - Newsletters are only saved as PDF files
        - No emails are sent to the mailing list
        - Useful for testing or when you want to review newsletters before distribution
        
        **Note:** You can toggle this setting at any time without affecting SMTP configuration.
        """)
    
    with st.expander("How to configure SMTP settings"):
        st.markdown("""
        **SMTP (Simple Mail Transfer Protocol)** is used to send emails. You need to configure your mail server settings:
        
        **Required information:**
        - **SMTP Host**: The hostname of your mail server (e.g., smtp.gmail.com, smtp.office365.com)
        - **SMTP Port**: Usually 587 for TLS or 465 for SSL
        - **Username**: Your email address or SMTP username
        - **Password**: Your email password or app-specific password
        
        **Common SMTP providers:**
        - **Gmail**: smtp.gmail.com:587 (requires app-specific password)
        - **Outlook/Office 365**: smtp.office365.com:587
        - **Yahoo**: smtp.mail.yahoo.com:587
        - **Corporate mail servers**: Contact your IT department for details
        
        **Testing connection:**
        1. Enter your SMTP settings in the form above
        2. Click "🔍 Test Connection" to verify the settings work
        3. If successful, click "💾 Save Settings" to store the configuration
        
        **Note:** The system validates the connection before saving to ensure settings are correct.
        """)
    
    with st.expander("Security and privacy"):
        st.markdown("""
        **Password encryption:**
        - SMTP passwords are encrypted using Fernet symmetric encryption before storage
        - Passwords are only decrypted in memory when needed for sending emails
        - Encrypted passwords are stored in the local database
        
        **Connection security:**
        - The system uses TLS encryption for SMTP connections
        - Credentials are never logged or displayed in plain text
        - All communication with the SMTP server is encrypted
        
        **Best practices:**
        - Use app-specific passwords instead of your main email password
        - Regularly rotate SMTP credentials
        - Ensure the Docker container is running in a secure environment
        - Limit access to the Newsletter System to authorized administrators only
        """)
    
    with st.expander("Troubleshooting SMTP issues"):
        st.markdown("""
        **Common issues and solutions:**
        
        **Authentication failed:**
        - Verify your username and password are correct
        - For Gmail, use an app-specific password (not your regular password)
        - Check if two-factor authentication is enabled on your account
        
        **Connection failed:**
        - Verify the SMTP host and port are correct
        - Check if your firewall allows outbound connections on the SMTP port
        - Ensure the Docker container has internet access
        
        **Connection timeout:**
        - The SMTP server may be down or unreachable
        - Try a different SMTP port (587 or 465)
        - Contact your IT department if using a corporate mail server
        
        **TLS/SSL errors:**
        - Ensure you're using the correct port (587 for TLS, 465 for SSL)
        - Some servers require specific TLS versions
        
        **Still having issues?**
        - Test your SMTP settings using an email client first
        - Contact your email provider or IT department for assistance
        - Check the Docker logs for detailed error messages
        """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 1rem;">
        <small>💡 Tip: Always test your SMTP connection before saving to ensure email delivery works correctly.</small>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
