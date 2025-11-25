"""
Mailing List configuration page for the Weekly Newsletter System.
Allows admins to configure email recipients for newsletter distribution.
"""

import streamlit as st
import logging
import sys
from pathlib import Path

# Add app directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.config_service import ConfigurationService
from app.utils.validators import email_is_valid


logger = logging.getLogger(__name__)


def main():
    """Main mailing list configuration page."""
    st.set_page_config(
        page_title="Mailing List - Newsletter System",
        page_icon="📧",
        layout="wide"
    )
    
    # Page header
    st.markdown(
        '<div style="font-size: 2rem; color: #00008F; font-weight: bold; margin-bottom: 1rem;">📧 Mailing List</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        "Configure email recipients who will receive the weekly newsletter."
    )
    
    st.markdown("---")
    
    # Initialize configuration service
    config_service = ConfigurationService()
    
    # Add new email section
    st.subheader("➕ Add New Email Address")
    
    col1, col2 = st.columns([4, 1])
    
    with col1:
        new_email = st.text_input(
            "Enter an email address",
            placeholder="e.g., employee@axaitaly.com",
            key="new_email_input",
            label_visibility="collapsed"
        )
    
    with col2:
        add_button = st.button("Add", type="primary", use_container_width=True)
    
    # Handle add button click
    if add_button:
        if new_email and new_email.strip():
            email_text = new_email.strip()
            
            # Validate email format
            if not email_is_valid(email_text):
                st.error(f"❌ Invalid email format: '{email_text}'. Please enter a valid email address.")
            else:
                # Add to database
                success = config_service.add_email(email_text)
                
                if success:
                    st.success(f"✅ Added email address: '{email_text}'")
                    # Clear the input by rerunning
                    st.rerun()
                else:
                    st.error(f"❌ Failed to add email address. It may already exist.")
        else:
            st.warning("⚠️ Please enter a valid email address.")
    
    st.markdown("---")
    
    # Display existing email addresses
    st.subheader("📋 Configured Email Addresses")
    
    # Load all email addresses
    try:
        emails = config_service.get_all_emails()
        
        if not emails:
            st.info(
                "No email addresses configured yet. Add your first recipient above to start building your mailing list."
            )
        else:
            st.markdown(
                f"**Total recipients:** {len(emails)}"
            )
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Display emails as bubbles with remove buttons
            for idx, email in enumerate(emails):
                col1, col2 = st.columns([5, 1])
                
                with col1:
                    st.markdown(
                        f"""
                        <div style="
                            display: inline-block;
                            background-color: #00008F;
                            color: white;
                            padding: 0.5rem 1.5rem;
                            border-radius: 25px;
                            margin: 0.25rem;
                            font-size: 1rem;
                            font-weight: 500;
                        ">
                            {email}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                
                with col2:
                    # Remove button for each email
                    if st.button("🗑️ Remove", key=f"remove_{idx}_{email}", help=f"Remove '{email}'"):
                        # Remove from database
                        success = config_service.remove_email(email)
                        
                        if success:
                            st.success(f"✅ Removed email address: '{email}'")
                            # Rerun to refresh the list
                            st.rerun()
                        else:
                            st.error(f"❌ Failed to remove email address: '{email}'")
                
                # Add spacing between bubbles
                st.markdown("<br>", unsafe_allow_html=True)
    
    except Exception as e:
        logger.error(f"Failed to load email addresses: {str(e)}")
        st.error(f"❌ Failed to load email addresses: {str(e)}")
    
    st.markdown("---")
    
    # Information section
    st.subheader("ℹ️ About Mailing List")
    
    with st.expander("What is the mailing list?"):
        st.markdown("""
        The **mailing list** contains all email addresses that will receive the weekly newsletter.
        
        **How it works:**
        - When automatic email sending is enabled, newsletters are sent to all addresses in this list
        - Each recipient receives the same PDF newsletter as an email attachment
        - Failed deliveries are logged but don't prevent sending to other recipients
        
        **Best practices:**
        - Use valid corporate email addresses
        - Keep the list up to date by removing inactive employees
        - Test with a small group before adding all recipients
        - Verify SMTP settings are configured correctly before adding many recipients
        """)
    
    with st.expander("How to manage email addresses"):
        st.markdown("""
        **Adding email addresses:**
        1. Type an email address in the text field above
        2. Click the "Add" button
        3. The system will validate the email format
        4. Valid emails will appear in the list below
        
        **Removing email addresses:**
        1. Find the email you want to remove in the list
        2. Click the "🗑️ Remove" button next to it
        3. The email will be removed from the database
        
        **Email validation:**
        - Emails must contain an @ symbol
        - Emails must have a valid domain (e.g., .com, .it, .org)
        - Invalid formats will be rejected with an error message
        
        **Note:** Changes take effect immediately for the next newsletter distribution.
        """)
    
    with st.expander("Privacy and security"):
        st.markdown("""
        **Data protection:**
        - Email addresses are stored securely in the local database
        - The system runs in an isolated Docker container
        - No email addresses are shared with external services (except the configured SMTP server)
        
        **GDPR compliance:**
        - Only add email addresses of employees who should receive the newsletter
        - Remove email addresses when employees leave or opt out
        - The system administrator is responsible for maintaining an accurate mailing list
        """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 1rem;">
        <small>💡 Tip: Test newsletter delivery with a small group before adding all recipients.</small>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
