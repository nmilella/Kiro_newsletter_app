"""
S3 Settings page for configuring AWS S3 upload.
"""

import streamlit as st
import sys
from pathlib import Path

# Add app directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.config_service import ConfigurationService
from app.services.s3_service import S3UploadService
from app.models.s3_config import S3Config


def main():
    """Main S3 settings page."""
    st.set_page_config(
        page_title="S3 Settings - Newsletter System",
        page_icon="☁️",
        layout="wide"
    )
    
    # Page header
    st.markdown(
        '<div style="font-size: 2rem; color: #00008F; font-weight: bold; margin-bottom: 1rem;">☁️ AWS S3 Settings</div>',
        unsafe_allow_html=True
    )
    st.markdown("Configure AWS S3 for automatic PDF upload to cloud storage.")
    
    st.markdown("---")
    
    # Initialize configuration service
    config_service = ConfigurationService()
    
    # Get current configuration
    current_s3_config = config_service.get_s3_config()
    s3_upload_enabled = config_service.get_s3_upload_enabled()
    
    # Storage Configuration Section
    st.subheader("💾 Storage Configuration")
    
    # Get current local storage settings
    local_storage_enabled = config_service.get_local_storage_enabled()
    local_storage_path = config_service.get_local_storage_path()
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### 📁 Local Storage")
        st.markdown("""
        Save PDF newsletters to local file system.
        """)
        
        new_local_enabled = st.toggle(
            "Enable Local Storage",
            value=local_storage_enabled,
            key="local_storage_toggle",
            help="Save PDFs to local file system"
        )
        
        # Update if changed
        if new_local_enabled != local_storage_enabled:
            if config_service.set_local_storage_enabled(new_local_enabled):
                st.success(f"✅ Local storage {'enabled' if new_local_enabled else 'disabled'}")
                st.rerun()
            else:
                st.error("❌ Failed to update local storage status")
        
        # Local storage path configuration
        if new_local_enabled:
            new_local_path = st.text_input(
                "Local Storage Path",
                value=local_storage_path,
                placeholder="pdfs",
                help="Directory where PDFs will be saved (e.g., 'pdfs', '/app/pdfs', 'newsletters/2025')",
                key="local_path_input"
            )
            
            if new_local_path != local_storage_path:
                if st.button("💾 Update Path", key="update_local_path"):
                    if config_service.set_local_storage_path(new_local_path):
                        st.success(f"✅ Local storage path updated to: {new_local_path}")
                        st.rerun()
                    else:
                        st.error("❌ Failed to update local storage path")
    
    with col2:
        st.markdown("### ☁️ S3 Upload")
        st.markdown("""
        Upload PDF newsletters to AWS S3 bucket.
        """)
        
        new_s3_enabled = st.toggle(
            "Enable S3 Upload",
            value=s3_upload_enabled,
            key="s3_upload_toggle",
            help="Upload PDFs to AWS S3"
        )
        
        # Update if changed
        if new_s3_enabled != s3_upload_enabled:
            if config_service.set_s3_upload_enabled(new_s3_enabled):
                st.success(f"✅ S3 upload {'enabled' if new_s3_enabled else 'disabled'}")
                st.rerun()
            else:
                st.error("❌ Failed to update S3 upload status")
    
    # Warning if both are disabled
    if not new_local_enabled and not new_s3_enabled:
        st.error("⚠️ **Warning**: Both local storage and S3 upload are disabled. PDFs will not be saved!")
    elif new_local_enabled and new_s3_enabled:
        st.info("ℹ️ **Dual Storage**: PDFs will be saved both locally and uploaded to S3")
    elif new_local_enabled:
        st.info("ℹ️ **Local Only**: PDFs will be saved only to local storage")
    elif new_s3_enabled:
        st.info("ℹ️ **S3 Only**: PDFs will be uploaded to S3 only (temporary local file will be deleted)")
    
    st.markdown("---")
    
    # S3 Configuration Form
    st.subheader("⚙️ S3 Configuration")
    
    # Show current configuration status
    if current_s3_config:
        st.info("✅ S3 configuration exists. Update the fields below to modify.")
    else:
        st.warning("⚠️ No S3 configuration found. Please configure AWS credentials below.")
    
    with st.form("s3_config_form"):
        st.markdown("### AWS Credentials")
        
        # Show info if config exists
        if current_s3_config:
            st.info("ℹ️ Configuration exists. Leave credential fields empty to keep existing values, or fill them to update.")
        
        col1, col2 = st.columns(2)
        
        with col1:
            aws_access_key_id = st.text_input(
                "AWS Access Key ID",
                value="",
                type="password",
                placeholder="AKIAIOSFODNN7EXAMPLE" if not current_s3_config else "••••••••••••••••",
                help="Your AWS Access Key ID (leave empty to keep existing)"
            )
            
            aws_region = st.selectbox(
                "AWS Region",
                options=[
                    "eu-south-1",  # Milan
                    "eu-west-1",   # Ireland
                    "eu-central-1", # Frankfurt
                    "us-east-1",   # N. Virginia
                    "us-west-2",   # Oregon
                ],
                index=0 if not current_s3_config else (
                    ["eu-south-1", "eu-west-1", "eu-central-1", "us-east-1", "us-west-2"].index(current_s3_config.aws_region)
                    if current_s3_config.aws_region in ["eu-south-1", "eu-west-1", "eu-central-1", "us-east-1", "us-west-2"]
                    else 0
                ),
                help="AWS Region where your S3 bucket is located"
            )
        
        with col2:
            aws_secret_access_key = st.text_input(
                "AWS Secret Access Key",
                value="",
                type="password",
                placeholder="wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY" if not current_s3_config else "••••••••••••••••••••••••••••••••••••••••",
                help="Your AWS Secret Access Key (leave empty to keep existing)"
            )
        
        st.markdown("### S3 Bucket Configuration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            s3_bucket_name = st.text_input(
                "S3 Bucket Name",
                value=current_s3_config.s3_bucket_name if current_s3_config else "",
                placeholder="my-newsletter-bucket",
                help="Name of the S3 bucket where PDFs will be uploaded"
            )
        
        with col2:
            s3_path_prefix = st.text_input(
                "S3 Path Prefix",
                value=current_s3_config.s3_path_prefix if current_s3_config else "newsletters/",
                placeholder="newsletters/",
                help="Path prefix in the bucket (e.g., 'newsletters/' or 'pdfs/2025/')"
            )
        
        # Submit button
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col2:
            test_button = st.form_submit_button("🔍 Test Connection", use_container_width=True)
        
        with col3:
            save_button = st.form_submit_button("💾 Save Configuration", type="primary", use_container_width=True)
    
    # Handle test connection
    if test_button:
        # Check if this is a new configuration or update
        if current_s3_config:
            # Update mode: use existing credentials if fields are empty
            test_access_key = aws_access_key_id if aws_access_key_id else current_s3_config.aws_access_key_id
            test_secret_key = aws_secret_access_key if aws_secret_access_key else current_s3_config.aws_secret_access_key
            test_bucket = s3_bucket_name if s3_bucket_name else current_s3_config.s3_bucket_name
        else:
            # New configuration: all fields required
            if not aws_access_key_id or not aws_secret_access_key or not s3_bucket_name:
                st.error("❌ Please fill in all required fields (AWS credentials and bucket name)")
                st.stop()
            test_access_key = aws_access_key_id
            test_secret_key = aws_secret_access_key
            test_bucket = s3_bucket_name
        
        with st.spinner("Testing S3 connection..."):
            try:
                # Create temporary S3 config
                test_config = S3Config(
                    aws_access_key_id=test_access_key,
                    aws_secret_access_key=test_secret_key,
                    aws_region=aws_region,
                    s3_bucket_name=test_bucket,
                    s3_path_prefix=s3_path_prefix
                )
                
                # Test connection
                s3_service = S3UploadService(test_config)
                success, error_message = s3_service.test_connection()
                
                if success:
                    st.success(f"✅ Successfully connected to S3 bucket: {test_bucket}")
                else:
                    st.error(f"❌ Connection failed: {error_message}")
            
            except ValueError as e:
                st.error(f"❌ Configuration error: {str(e)}")
            except Exception as e:
                st.error(f"❌ Unexpected error: {str(e)}")
    
    # Handle save configuration
    if save_button:
        # Check if this is a new configuration or update
        if current_s3_config:
            # Update mode: use existing credentials if fields are empty
            final_access_key = aws_access_key_id if aws_access_key_id else current_s3_config.aws_access_key_id
            final_secret_key = aws_secret_access_key if aws_secret_access_key else current_s3_config.aws_secret_access_key
            final_bucket = s3_bucket_name if s3_bucket_name else current_s3_config.s3_bucket_name
        else:
            # New configuration: all fields required
            if not aws_access_key_id or not aws_secret_access_key or not s3_bucket_name:
                st.error("❌ Please fill in all required fields (AWS credentials and bucket name)")
                st.stop()
            final_access_key = aws_access_key_id
            final_secret_key = aws_secret_access_key
            final_bucket = s3_bucket_name
        
        # Validate we have all required data
        if not final_access_key or not final_secret_key or not final_bucket:
            st.error("❌ Missing required configuration. Please fill in all fields.")
        else:
            # Save configuration
            success = config_service.save_s3_config(
                aws_access_key_id=final_access_key,
                aws_secret_access_key=final_secret_key,
                aws_region=aws_region,
                s3_bucket_name=final_bucket,
                s3_path_prefix=s3_path_prefix
            )
            
            if success:
                st.success("✅ S3 configuration saved successfully!")
                st.info("💡 Don't forget to enable S3 upload using the toggle above")
                st.rerun()
            else:
                st.error("❌ Failed to save S3 configuration")
    
    st.markdown("---")
    
    # Information section
    st.subheader("ℹ️ About S3 Upload")
    
    with st.expander("What is S3 Upload?"):
        st.markdown("""
        **AWS S3 (Simple Storage Service)** is a cloud storage service that provides secure, durable, 
        and scalable object storage.
        
        **Benefits of S3 Upload:**
        - **Backup**: Automatic cloud backup of all generated newsletters
        - **Accessibility**: Access PDFs from anywhere with internet connection
        - **Durability**: 99.999999999% (11 9's) durability
        - **Scalability**: Unlimited storage capacity
        - **Security**: Server-side encryption (AES-256) enabled by default
        
        **How it works:**
        - When newsletter generation completes, the PDF is automatically uploaded to your S3 bucket
        - PDFs are saved both locally and in S3 (dual storage)
        - If S3 upload fails, the local PDF is still available
        """)
    
    with st.expander("How to get AWS credentials"):
        st.markdown("""
        **Steps to create AWS credentials:**
        
        1. **Log in to AWS Console**: https://console.aws.amazon.com
        2. **Navigate to IAM** (Identity and Access Management)
        3. **Create a new user** or use an existing one
        4. **Attach S3 permissions**:
           - Policy: `AmazonS3FullAccess` (or create a custom policy with limited permissions)
        5. **Create Access Key**:
           - Go to "Security credentials" tab
           - Click "Create access key"
           - Choose "Application running outside AWS"
           - Download or copy the credentials
        
        **Minimum required permissions:**
        ```json
        {
          "Version": "2012-10-17",
          "Statement": [
            {
              "Effect": "Allow",
              "Action": [
                "s3:PutObject",
                "s3:GetObject",
                "s3:ListBucket"
              ],
              "Resource": [
                "arn:aws:s3:::your-bucket-name/*",
                "arn:aws:s3:::your-bucket-name"
              ]
            }
          ]
        }
        ```
        
        ⚠️ **Security Note**: Never share your AWS credentials. They are encrypted before being stored in the database.
        """)
    
    with st.expander("S3 bucket configuration"):
        st.markdown("""
        **Bucket Name:**
        - Must be globally unique across all AWS accounts
        - Can contain lowercase letters, numbers, and hyphens
        - Must be between 3 and 63 characters
        - Example: `axa-italy-newsletters`
        
        **Path Prefix:**
        - Organizes files within your bucket
        - Acts like a folder structure
        - Must end with `/`
        - Examples:
          - `newsletters/` - All PDFs in newsletters folder
          - `newsletters/2025/` - Organized by year
          - `pdfs/weekly/` - Custom organization
        
        **Region:**
        - Choose the region closest to your location for better performance
        - `eu-south-1` (Milan) - Recommended for Italy
        - `eu-west-1` (Ireland) - Alternative for Europe
        - `eu-central-1` (Frankfurt) - Alternative for Europe
        
        **File naming:**
        - PDFs are uploaded with their original filename
        - Example: `newsletter_20251122_143052.pdf`
        - Full S3 path: `s3://your-bucket/newsletters/newsletter_20251122_143052.pdf`
        """)
    
    with st.expander("Troubleshooting"):
        st.markdown("""
        **Common issues:**
        
        **"Bucket does not exist"**
        - Verify the bucket name is correct
        - Ensure the bucket exists in the specified region
        - Create the bucket in AWS Console if needed
        
        **"Access denied"**
        - Check that your AWS credentials have S3 permissions
        - Verify the IAM policy allows `s3:PutObject` and `s3:ListBucket`
        - Ensure bucket policy doesn't block access
        
        **"Invalid credentials"**
        - Verify Access Key ID and Secret Access Key are correct
        - Check if credentials have been rotated or deactivated
        - Ensure no extra spaces in the credentials
        
        **"Connection timeout"**
        - Check internet connectivity
        - Verify firewall/proxy settings
        - Ensure Docker container has internet access
        
        **Upload fails but local PDF works:**
        - This is expected behavior - local PDF is always saved first
        - Check S3 configuration and credentials
        - Review application logs for detailed error messages
        """)
    
    # Current configuration display
    if current_s3_config:
        st.markdown("---")
        st.subheader("📋 Current Configuration")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Region", current_s3_config.aws_region)
        
        with col2:
            st.metric("Bucket", current_s3_config.s3_bucket_name)
        
        with col3:
            st.metric("Path Prefix", current_s3_config.s3_path_prefix)
        
        # Show masked credentials
        st.text(f"🔑 Access Key ID: {'*' * 16}{current_s3_config.aws_access_key_id[-4:]}")
        st.text(f"🔐 Secret Access Key: {'*' * 36}****")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; padding: 1rem;">
        <small>🔒 All AWS credentials are encrypted before being stored in the database.</small>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
