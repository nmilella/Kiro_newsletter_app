"""
Dashboard page for the Weekly Newsletter System.
Displays recent generation history and provides manual generation trigger.
"""

import streamlit as st
import logging
import sys
from pathlib import Path
from datetime import datetime

# Add app directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.newsletter_service import NewsletterGenerationService
from app.services.config_service import ConfigurationService
from app.database.db_manager import get_db_manager


logger = logging.getLogger(__name__)


def load_generation_history(limit: int = 10):
    """
    Load recent generation history from the database.
    
    Args:
        limit: Maximum number of records to retrieve
        
    Returns:
        List of generation history records
    """
    try:
        db_manager = get_db_manager()
        query = """
            SELECT 
                id,
                pdf_filename,
                article_count,
                email_sent,
                email_count,
                status,
                error_message,
                created_at
            FROM generation_history
            ORDER BY created_at DESC
            LIMIT ?
        """
        return db_manager.execute_query(query, (limit,))
    except Exception as e:
        logger.error(f"Failed to load generation history: {str(e)}")
        return []


def format_timestamp(timestamp_str: str) -> str:
    """
    Format timestamp string for display.
    
    Args:
        timestamp_str: Timestamp string from database
        
    Returns:
        Formatted timestamp string
    """
    try:
        dt = datetime.fromisoformat(timestamp_str)
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except Exception:
        return timestamp_str


def get_status_emoji(status: str) -> str:
    """
    Get emoji for generation status.
    
    Args:
        status: Status string ('success', 'partial', 'failed')
        
    Returns:
        Emoji string
    """
    status_map = {
        'success': '✅',
        'partial': '⚠️',
        'failed': '❌'
    }
    return status_map.get(status, '❓')


def main():
    """Main dashboard page."""
    st.set_page_config(
        page_title="Dashboard - Newsletter System",
        page_icon="📊",
        layout="wide"
    )
    
    # Page header
    st.markdown('<div style="font-size: 2rem; color: #00008F; font-weight: bold; margin-bottom: 1rem;">📊 Dashboard</div>', unsafe_allow_html=True)
    st.markdown("Generate newsletters manually and view recent generation history.")
    
    st.markdown("---")
    
    # Manual Generation Section
    st.subheader("🚀 Manual Generation")
    
    # Configuration section
    config_service = ConfigurationService()
    current_max_articles = config_service.get_max_articles_per_newsletter()
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("""
        Click the button below to manually trigger newsletter generation. 
        The system will fetch news articles, generate a PDF, and send emails (if enabled).
        """)
    
    with col2:
        # Max articles configuration
        max_articles = st.number_input(
            "📊 Max Articles per Newsletter",
            min_value=1,
            max_value=100,
            value=current_max_articles,
            step=1,
            help="Maximum number of top articles to include in the newsletter"
        )
        
        # Update if changed
        if max_articles != current_max_articles:
            if config_service.set_max_articles_per_newsletter(max_articles):
                st.success(f"✅ Max articles updated to {max_articles}")
                st.rerun()
            else:
                st.error("❌ Failed to update max articles")
    
    # Generate button
    generate_button = st.button("📰 Generate Newsletter", type="primary", use_container_width=True)
    
    # Handle generation button click
    if generate_button:
        st.markdown("---")
        
        # Show progress indicator
        with st.spinner("🔄 Generating newsletter..."):
            progress_placeholder = st.empty()
            
            # Update progress messages
            progress_placeholder.info("📡 Fetching news articles from configured APIs...")
            
            # Trigger generation
            newsletter_service = NewsletterGenerationService()
            result = newsletter_service.generate()
            
            progress_placeholder.empty()
        
        # Display result
        if result.success:
            # Success message
            st.success(f"✅ Newsletter generated successfully!")
            
            # Display details
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Articles Fetched", result.article_count)
            
            with col2:
                if result.pdf_path:
                    pdf_filename = Path(result.pdf_path).name
                    st.metric("PDF Filename", pdf_filename)
                else:
                    st.metric("PDF Filename", "N/A")
            
            with col3:
                if result.email_result:
                    email_status = f"{result.email_result.successful}/{result.email_result.total_recipients}"
                    st.metric("Emails Sent", email_status)
                else:
                    st.metric("Emails Sent", "Disabled")
            
            # Show PDF path
            if result.pdf_path:
                st.info(f"📄 PDF saved to: `{result.pdf_path}`")
            
            # Show email details if applicable
            if result.email_result and result.email_result.failed > 0:
                st.warning(f"⚠️ {result.email_result.failed} email(s) failed to send")
                with st.expander("View failed recipients"):
                    for email in result.email_result.failed_addresses:
                        error_msg = result.email_result.error_messages.get(email, "Unknown error")
                        st.text(f"• {email}: {error_msg}")
        
        else:
            # Error message
            st.error(f"❌ Newsletter generation failed!")
            
            if result.error_message:
                st.error(f"**Error details:** {result.error_message}")
            
            # Show troubleshooting tips
            with st.expander("💡 Troubleshooting Tips"):
                st.markdown("""
                **Common issues:**
                - **No macro arguments configured**: Go to the Macro Arguments page and add topics
                - **No API sources enabled**: Go to the API Sources page and enable at least one API
                - **API key issues**: Check that your API keys are valid and have not expired
                - **Network issues**: Ensure the container has internet access
                - **SMTP issues**: Check your email settings if auto-send is enabled
                """)
    
    st.markdown("---")
    
    # Generation History Section
    st.subheader("📜 Recent Generation History")
    
    # Load history
    history = load_generation_history(limit=10)
    
    if not history:
        st.info("No generation history yet. Click the 'Generate Newsletter' button to create your first newsletter.")
    else:
        # Display history in a table-like format
        for record in history:
            status = record['status']
            status_emoji = get_status_emoji(status)
            timestamp = format_timestamp(record['created_at'])
            
            # Create expandable section for each record
            with st.expander(f"{status_emoji} {timestamp} - {status.upper()}", expanded=False):
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Status", f"{status_emoji} {status.capitalize()}")
                
                with col2:
                    st.metric("Articles", record['article_count'])
                
                with col3:
                    email_status = "Yes" if record['email_sent'] else "No"
                    st.metric("Email Sent", email_status)
                
                with col4:
                    if record['email_sent']:
                        st.metric("Recipients", record['email_count'])
                    else:
                        st.metric("Recipients", "N/A")
                
                # Show PDF filename
                if record['pdf_filename']:
                    st.text(f"📄 PDF: {record['pdf_filename']}")
                
                # Show error message if failed
                if record['error_message']:
                    st.error(f"Error: {record['error_message']}")
    
    st.markdown("---")
    
    # Quick Stats
    st.subheader("📈 Quick Statistics")
    
    try:
        db_manager = get_db_manager()
        
        # Get total generations
        total_query = "SELECT COUNT(*) as count FROM generation_history"
        total_result = db_manager.execute_query(total_query)
        total_generations = total_result[0]['count'] if total_result else 0
        
        # Get successful generations
        success_query = "SELECT COUNT(*) as count FROM generation_history WHERE status = 'success'"
        success_result = db_manager.execute_query(success_query)
        successful_generations = success_result[0]['count'] if success_result else 0
        
        # Get total articles
        articles_query = "SELECT SUM(article_count) as total FROM generation_history WHERE status IN ('success', 'partial')"
        articles_result = db_manager.execute_query(articles_query)
        total_articles = articles_result[0]['total'] if articles_result and articles_result[0]['total'] else 0
        
        # Get total emails sent
        emails_query = "SELECT SUM(email_count) as total FROM generation_history WHERE email_sent = 1"
        emails_result = db_manager.execute_query(emails_query)
        total_emails = emails_result[0]['total'] if emails_result and emails_result[0]['total'] else 0
        
        # Display metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Generations", total_generations)
        
        with col2:
            st.metric("Successful", successful_generations)
        
        with col3:
            st.metric("Total Articles", total_articles)
        
        with col4:
            st.metric("Emails Sent", total_emails)
    
    except Exception as e:
        logger.error(f"Failed to load statistics: {str(e)}")
        st.error("Failed to load statistics")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 1rem;">
        <small>💡 Tip: Configure automatic generation in the Schedule page to run newsletters weekly without manual intervention.</small>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
