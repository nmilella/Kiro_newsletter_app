"""
API Sources configuration page for the Weekly Newsletter System.
Allows admins to configure news API sources and their API keys.
"""

import streamlit as st
import logging
import sys
from pathlib import Path

# Add app directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.config_service import ConfigurationService
from app.utils.validators import url_is_valid


logger = logging.getLogger(__name__)


def mask_api_key(api_key: str) -> str:
    """
    Mask an API key for display, showing only the last 4 characters.
    
    Args:
        api_key: The API key to mask
        
    Returns:
        str: Masked API key string
    """
    if not api_key or len(api_key) < 4:
        return "••••••••"
    return "••••••••" + api_key[-4:]


def main():
    """Main API sources configuration page."""
    st.set_page_config(
        page_title="API Sources - Newsletter System",
        page_icon="🔌",
        layout="wide"
    )
    
    # Page header
    st.markdown(
        '<div style="font-size: 2rem; color: #00008F; font-weight: bold; margin-bottom: 1rem;">🔌 API Sources</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        "Configure news API sources and manage API keys for newsletter content."
    )
    
    st.markdown("---")
    
    # Initialize configuration service
    config_service = ConfigurationService()
    
    # Load all API sources
    try:
        api_sources = config_service.get_all_api_sources()
        
        if not api_sources:
            st.warning("⚠️ No API sources configured. Add a custom API source below to get started.")
        else:
            # Display existing API sources
            st.subheader("📡 Configured API Sources")
            
            st.markdown(f"**Total sources:** {len(api_sources)} | **Enabled:** {sum(1 for s in api_sources if s.enabled)}")
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Display each API source
            for source in api_sources:
                with st.container():
                    # Create a card-like container
                    st.markdown(
                        f"""
                        <div style="
                            background-color: {'#e8f4f8' if source.enabled else '#f5f5f5'};
                            padding: 1rem;
                            border-radius: 10px;
                            border-left: 5px solid {'#00008F' if source.enabled else '#cccccc'};
                            margin-bottom: 1rem;
                        ">
                            <div style="font-size: 1.2rem; font-weight: bold; color: #00008F;">
                                {source.name}
                                {'<span style="background-color: #4CAF50; color: white; padding: 0.2rem 0.5rem; border-radius: 5px; font-size: 0.8rem; margin-left: 0.5rem;">ENABLED</span>' if source.enabled else '<span style="background-color: #999; color: white; padding: 0.2rem 0.5rem; border-radius: 5px; font-size: 0.8rem; margin-left: 0.5rem;">DISABLED</span>'}
                                {'<span style="background-color: #FF9800; color: white; padding: 0.2rem 0.5rem; border-radius: 5px; font-size: 0.8rem; margin-left: 0.5rem;">CUSTOM</span>' if source.is_custom else ''}
                            </div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    
                    col1, col2, col3 = st.columns([3, 2, 1])
                    
                    with col1:
                        st.text(f"🔗 URL: {source.api_url}")
                        
                        # API Key input
                        current_key_display = mask_api_key(source.api_key) if source.api_key else "Not set"
                        st.text(f"🔑 API Key: {current_key_display}")
                        
                        # API Key update input
                        new_key = st.text_input(
                            f"Update API Key for {source.name}",
                            value="",
                            type="password",
                            key=f"api_key_{source.id}",
                            placeholder="Enter new API key (leave empty to keep current)",
                            label_visibility="collapsed"
                        )
                        
                        if new_key:
                            if st.button(f"💾 Save Key", key=f"save_key_{source.id}"):
                                success = config_service.update_api_key(source.id, new_key)
                                if success:
                                    st.success(f"✅ API key updated for {source.name}")
                                    st.rerun()
                                else:
                                    st.error(f"❌ Failed to update API key")
                    
                    with col2:
                        # Enable/Disable toggle
                        current_status = source.enabled
                        new_status = st.checkbox(
                            "Enable this API source",
                            value=current_status,
                            key=f"enabled_{source.id}"
                        )
                        
                        # Update status if changed
                        if new_status != current_status:
                            if new_status:
                                success = config_service.enable_api_source(source.id)
                                if success:
                                    st.success(f"✅ Enabled {source.name}")
                                    st.rerun()
                                else:
                                    st.error(f"❌ Failed to enable {source.name}")
                            else:
                                success = config_service.disable_api_source(source.id)
                                if success:
                                    st.success(f"✅ Disabled {source.name}")
                                    st.rerun()
                                else:
                                    st.error(f"❌ Failed to disable {source.name}")
                    
                    with col3:
                        # Status indicator
                        if source.enabled:
                            st.markdown("### ✅")
                            st.markdown("**Active**")
                        else:
                            st.markdown("### ⭕")
                            st.markdown("**Inactive**")
                    
                    st.markdown("<br>", unsafe_allow_html=True)
    
    except Exception as e:
        logger.error(f"Failed to load API sources: {str(e)}")
        st.error(f"❌ Failed to load API sources: {str(e)}")
    
    st.markdown("---")
    
    # Add custom API source section
    st.subheader("➕ Add Custom API Source")
    
    with st.expander("Add a new custom API source", expanded=False):
        col1, col2 = st.columns(2)
        
        with col1:
            custom_name = st.text_input(
                "API Source Name",
                placeholder="e.g., My Custom News API",
                key="custom_name"
            )
            
            custom_url = st.text_input(
                "API Endpoint URL",
                placeholder="https://api.example.com/news",
                key="custom_url"
            )
        
        with col2:
            custom_key = st.text_input(
                "API Key (optional)",
                type="password",
                placeholder="Enter API key if required",
                key="custom_key"
            )
        
        add_custom_button = st.button("➕ Add Custom Source", type="primary")
        
        if add_custom_button:
            # Validate inputs
            if not custom_name or not custom_name.strip():
                st.error("❌ Please enter a name for the API source")
            elif not custom_url or not custom_url.strip():
                st.error("❌ Please enter an API endpoint URL")
            elif not url_is_valid(custom_url):
                st.error("❌ Invalid URL format. URL must start with http:// or https://")
            else:
                # Add custom API source
                success = config_service.add_custom_api_source(
                    custom_name.strip(),
                    custom_url.strip(),
                    custom_key.strip() if custom_key else None
                )
                
                if success:
                    st.success(f"✅ Added custom API source: {custom_name}")
                    st.rerun()
                else:
                    st.error("❌ Failed to add custom API source")
    
    st.markdown("---")
    
    # Information section
    st.subheader("ℹ️ About API Sources")
    
    with st.expander("What are API sources?"):
        st.markdown("""
        **API sources** are external news services that provide article data for your newsletters.
        
        **Supported APIs:**
        - **NewsAPI.org**: Comprehensive news aggregation from thousands of sources
        - **GNews.io**: Global news articles in multiple languages
        - **The Guardian API**: Quality journalism from The Guardian newspaper
        
        **How they work:**
        - When generating a newsletter, the system queries all enabled APIs
        - Each API is queried with your configured macro arguments (topics)
        - Results are aggregated, deduplicated, and ranked by relevance
        - You need valid API keys for each service you want to use
        
        **Getting API keys:**
        - Visit the API provider's website and sign up for a free account
        - Most providers offer free tiers suitable for internal newsletters
        - Copy your API key and paste it in the field above
        """)
    
    with st.expander("How to manage API sources"):
        st.markdown("""
        **Enabling/Disabling sources:**
        - Check the "Enable this API source" checkbox to activate a source
        - Uncheck to disable a source without deleting it
        - Disabled sources won't be queried during newsletter generation
        
        **Updating API keys:**
        - Enter your API key in the password field under each source
        - Click "💾 Save Key" to update the key
        - Keys are stored securely in the database
        
        **Adding custom sources:**
        1. Click "Add a new custom API source" to expand the form
        2. Enter a name for your custom source
        3. Enter the API endpoint URL (must be valid http/https URL)
        4. Optionally enter an API key if required
        5. Click "➕ Add Custom Source"
        
        **Best practices:**
        - Enable at least 2-3 API sources for diverse content
        - Keep your API keys secure and don't share them
        - Monitor your API usage to stay within free tier limits
        - Test your API keys by generating a newsletter
        """)
    
    with st.expander("API URL formats"):
        st.markdown("""
        **Default API endpoints:**
        
        - **NewsAPI.org**: `https://newsapi.org/v2/everything`
        - **GNews.io**: `https://gnews.io/api/v4/search`
        - **The Guardian**: `https://content.guardianapis.com/search`
        
        **Custom API requirements:**
        - Must use HTTP or HTTPS protocol
        - Should accept query parameters for search terms
        - Should return JSON responses
        - Should support standard REST API patterns
        """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 1rem;">
        <small>💡 Tip: Enable multiple API sources to get diverse news content and improve reliability.</small>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
