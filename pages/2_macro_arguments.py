"""
Macro Arguments configuration page for the Weekly Newsletter System.
Allows admins to configure topics for news selection.
"""

import streamlit as st
import logging
import sys
from pathlib import Path

# Add app directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.config_service import ConfigurationService


logger = logging.getLogger(__name__)


def render_bubble(argument: str, key_prefix: str = ""):
    """
    Render a bubble element for a macro argument with a remove button.
    
    Args:
        argument: The macro argument text
        key_prefix: Prefix for unique button keys
        
    Returns:
        bool: True if remove button was clicked, False otherwise
    """
    col1, col2 = st.columns([5, 1])
    
    with col1:
        st.markdown(
            f"""
            <div style="
                display: inline-block;
                background-color: #00008F;
                color: white;
                padding: 0.5rem 1rem;
                border-radius: 20px;
                margin: 0.25rem;
                font-size: 0.9rem;
            ">
                {argument}
            </div>
            """,
            unsafe_allow_html=True
        )
    
    with col2:
        # Return True if remove button is clicked
        return st.button("❌", key=f"{key_prefix}_remove_{argument}", help=f"Remove '{argument}'")


def main():
    """Main macro arguments configuration page."""
    st.set_page_config(
        page_title="Macro Arguments - Newsletter System",
        page_icon="🏷️",
        layout="wide"
    )
    
    # Page header
    st.markdown(
        '<div style="font-size: 2rem; color: #00008F; font-weight: bold; margin-bottom: 1rem;">🏷️ Macro Arguments</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        "Configure broad topic categories to filter news content for your newsletters."
    )
    
    st.markdown("---")
    
    # Initialize configuration service
    config_service = ConfigurationService()
    
    # Add new macro argument section
    st.subheader("➕ Add New Macro Argument")
    
    col1, col2 = st.columns([4, 1])
    
    with col1:
        new_argument = st.text_input(
            "Enter a macro argument",
            placeholder="e.g., technology, finance, healthcare",
            key="new_argument_input",
            label_visibility="collapsed"
        )
    
    with col2:
        add_button = st.button("Add", type="primary", use_container_width=True)
    
    # Handle add button click
    if add_button:
        if new_argument and new_argument.strip():
            argument_text = new_argument.strip()
            
            # Add to database
            success = config_service.add_macro_argument(argument_text)
            
            if success:
                st.success(f"✅ Added macro argument: '{argument_text}'")
                # Clear the input by rerunning
                st.rerun()
            else:
                st.error(f"❌ Failed to add macro argument. It may already exist.")
        else:
            st.warning("⚠️ Please enter a valid macro argument.")
    
    st.markdown("---")
    
    # Display existing macro arguments
    st.subheader("📋 Configured Macro Arguments")
    
    # Load all macro arguments
    try:
        arguments = config_service.get_all_macro_arguments()
        
        if not arguments:
            st.info(
                "No macro arguments configured yet. Add your first topic above to start filtering news content."
            )
        else:
            st.markdown(
                f"**Total arguments:** {len(arguments)}"
            )
            
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Display arguments as bubbles with remove buttons
            for idx, argument in enumerate(arguments):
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
                            {argument}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                
                with col2:
                    # Remove button for each argument
                    if st.button("🗑️ Remove", key=f"remove_{idx}_{argument}", help=f"Remove '{argument}'"):
                        # Remove from database
                        success = config_service.remove_macro_argument(argument)
                        
                        if success:
                            st.success(f"✅ Removed macro argument: '{argument}'")
                            # Rerun to refresh the list
                            st.rerun()
                        else:
                            st.error(f"❌ Failed to remove macro argument: '{argument}'")
                
                # Add spacing between bubbles
                st.markdown("<br>", unsafe_allow_html=True)
    
    except Exception as e:
        logger.error(f"Failed to load macro arguments: {str(e)}")
        st.error(f"❌ Failed to load macro arguments: {str(e)}")
    
    st.markdown("---")
    
    # Information section
    st.subheader("ℹ️ About Macro Arguments")
    
    with st.expander("What are macro arguments?"):
        st.markdown("""
        **Macro arguments** are broad topic categories that help filter and classify news content for your newsletters.
        
        **Examples:**
        - Technology
        - Finance
        - Healthcare
        - Insurance
        - Digital Transformation
        - Artificial Intelligence
        - Cybersecurity
        
        **How they work:**
        - When generating a newsletter, the system queries news APIs using these topics
        - Articles are classified based on which macro arguments they match
        - Articles are grouped by topic in the final PDF newsletter
        
        **Best practices:**
        - Use broad, general topics rather than very specific keywords
        - Keep the list focused (5-10 topics is usually sufficient)
        - Use industry-relevant terms that align with your audience's interests
        """)
    
    with st.expander("How to manage macro arguments"):
        st.markdown("""
        **Adding arguments:**
        1. Type a topic in the text field above
        2. Click the "Add" button
        3. The argument will appear in the list below
        
        **Removing arguments:**
        1. Find the argument you want to remove in the list
        2. Click the "🗑️ Remove" button next to it
        3. The argument will be removed from the database
        
        **Note:** Changes take effect immediately for the next newsletter generation.
        """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 1rem;">
        <small>💡 Tip: Configure at least 3-5 macro arguments to get diverse news content in your newsletters.</small>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
