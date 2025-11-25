"""
Main Streamlit application entry point for the Weekly Newsletter System.
Initializes database, starts scheduler, and configures the application.
"""

import streamlit as st
import sys
import os
from pathlib import Path

# Add app directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from app.database.db_manager import initialize_database
from app.services.scheduler_service import SchedulerService
from app.services.newsletter_service import NewsletterGenerationService
from app.utils.logger import configure_root_logger, get_logger
import logging


# Configure structured logging
configure_root_logger(level=logging.INFO)

logger = get_logger(__name__)


def initialize_app():
    """
    Initialize the application on startup.
    
    This function:
    1. Initializes the database with required tables
    2. Starts the scheduler service in the background
    3. Handles any startup failures gracefully
    
    Returns:
        bool: True if initialization successful, False otherwise
    """
    try:
        logger.info("Starting Weekly Newsletter System initialization")
        
        # Step 1: Initialize database
        logger.info("Initializing database...")
        initialize_database()
        logger.info("Database initialized successfully")
        
        # Step 2: Initialize scheduler service
        logger.info("Starting scheduler service...")
        
        # Create newsletter generation callback
        def generation_callback():
            """Callback function for scheduled newsletter generation."""
            newsletter_service = NewsletterGenerationService()
            result = newsletter_service.generate()
            if result.success:
                logger.info(f"Scheduled generation successful: {result.pdf_path}")
            else:
                logger.error(f"Scheduled generation failed: {result.error_message}")
        
        # Initialize and start scheduler
        scheduler = SchedulerService(generation_callback=generation_callback)
        scheduler.start()
        
        # Store scheduler in session state for access throughout the app
        st.session_state['scheduler'] = scheduler
        
        logger.info("Scheduler service started successfully")
        logger.info("Weekly Newsletter System initialization complete")
        
        return True
        
    except Exception as e:
        error_msg = f"Failed to initialize application: {str(e)}"
        logger.error(error_msg, exc_info=True)
        st.error(f"❌ Startup Error: {error_msg}")
        st.error("Please check the logs and ensure all dependencies are properly configured.")
        return False


def configure_page():
    """Configure Streamlit page settings and navigation."""
    st.set_page_config(
        page_title="Weekly Newsletter System",
        page_icon="📰",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Add custom CSS for better styling
    st.markdown("""
        <style>
        .main-header {
            font-size: 2.5rem;
            color: #00008F;
            font-weight: bold;
            margin-bottom: 1rem;
        }
        .sub-header {
            font-size: 1.2rem;
            color: #666;
            margin-bottom: 2rem;
        }
        </style>
    """, unsafe_allow_html=True)


def main():
    """Main application entry point."""
    # Configure page settings
    configure_page()
    
    # Initialize app on first run
    if 'initialized' not in st.session_state:
        with st.spinner("Initializing application..."):
            success = initialize_app()
            if success:
                st.session_state['initialized'] = True
            else:
                st.stop()
    
    # Display main page
    st.markdown('<div class="main-header">📰 Weekly Newsletter System</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">AXA Italy - Automated Newsletter Generation and Distribution</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Welcome message
    st.markdown("""
    ### Welcome to the Weekly Newsletter System
    
    This application helps you automatically generate and distribute weekly newsletters to AXA Italy employees.
    
    **Getting Started:**
    1. **Configure Macro Arguments** - Define the topics you want to track
    2. **Set Up API Sources** - Select and configure news API services
    3. **Add Recipients** - Build your mailing list
    4. **Configure Email Settings** - Set up SMTP and enable/disable auto-sending
    5. **Set Schedule** - Configure when newsletters should be generated automatically
    6. **Generate Newsletter** - Manually trigger generation or let it run on schedule
    
    Use the sidebar navigation to access different configuration pages.
    """)
    
    st.markdown("---")
    
    # System status
    st.subheader("📊 System Status")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Database", "✅ Connected")
    
    with col2:
        scheduler_status = "✅ Running" if 'scheduler' in st.session_state else "⚠️ Not Started"
        st.metric("Scheduler", scheduler_status)
    
    with col3:
        # Check if PDFs directory exists
        pdf_dir = Path("pdfs")
        pdf_count = len(list(pdf_dir.glob("*.pdf"))) if pdf_dir.exists() else 0
        st.metric("Generated Newsletters", pdf_count)
    
    st.markdown("---")
    
    # Quick actions
    st.subheader("⚡ Quick Actions")
    
    st.info("💡 **Tip:** Use the sidebar to navigate to different configuration pages.")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 1rem;">
        <small>Weekly Newsletter System v1.0 | AXA Italy Internal Communications</small>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
