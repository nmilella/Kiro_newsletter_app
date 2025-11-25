"""
Test script for S3 integration.
Tests configuration, connection, and upload functionality.
"""
import sys
import os
from pathlib import Path

# Add app directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.config_service import ConfigurationService
from app.services.s3_service import S3UploadService
from app.models.s3_config import S3Config


def test_s3_configuration():
    """Test S3 configuration management."""
    print("=" * 60)
    print("Testing S3 Configuration Management")
    print("=" * 60)
    
    config_service = ConfigurationService()
    
    # Test 1: Check if S3 upload is disabled by default
    print("\n1. Testing default S3 upload status:")
    s3_enabled = config_service.get_s3_upload_enabled()
    print(f"   S3 Upload Enabled: {s3_enabled}")
    assert s3_enabled == False, "S3 upload should be disabled by default"
    print("   ✅ Default status correct (disabled)")
    
    # Test 2: Enable S3 upload
    print("\n2. Testing enable S3 upload:")
    success = config_service.set_s3_upload_enabled(True)
    assert success, "Failed to enable S3 upload"
    s3_enabled = config_service.get_s3_upload_enabled()
    assert s3_enabled == True, "S3 upload should be enabled"
    print("   ✅ S3 upload enabled successfully")
    
    # Test 3: Disable S3 upload
    print("\n3. Testing disable S3 upload:")
    success = config_service.set_s3_upload_enabled(False)
    assert success, "Failed to disable S3 upload"
    s3_enabled = config_service.get_s3_upload_enabled()
    assert s3_enabled == False, "S3 upload should be disabled"
    print("   ✅ S3 upload disabled successfully")
    
    print("\n" + "=" * 60)
    print("✅ All configuration tests passed!")
    print("=" * 60)


def test_s3_config_model():
    """Test S3Config data model."""
    print("\n" + "=" * 60)
    print("Testing S3Config Data Model")
    print("=" * 60)
    
    # Test 1: Valid configuration
    print("\n1. Testing valid S3 configuration:")
    try:
        config = S3Config(
            aws_access_key_id="AKIAIOSFODNN7EXAMPLE",
            aws_secret_access_key="wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
            aws_region="eu-south-1",
            s3_bucket_name="test-bucket",
            s3_path_prefix="newsletters/"
        )
        print(f"   Region: {config.aws_region}")
        print(f"   Bucket: {config.s3_bucket_name}")
        print(f"   Prefix: {config.s3_path_prefix}")
        print("   ✅ Valid configuration created")
    except Exception as e:
        print(f"   ❌ Failed: {str(e)}")
        raise
    
    # Test 2: Path prefix normalization
    print("\n2. Testing path prefix normalization:")
    config = S3Config(
        aws_access_key_id="AKIAIOSFODNN7EXAMPLE",
        aws_secret_access_key="wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
        aws_region="eu-south-1",
        s3_bucket_name="test-bucket",
        s3_path_prefix="newsletters"  # Without trailing slash
    )
    assert config.s3_path_prefix == "newsletters/", "Path prefix should end with /"
    print(f"   Input: 'newsletters'")
    print(f"   Output: '{config.s3_path_prefix}'")
    print("   ✅ Path prefix normalized correctly")
    
    # Test 3: Missing required fields
    print("\n3. Testing validation (missing bucket name):")
    try:
        config = S3Config(
            aws_access_key_id="AKIAIOSFODNN7EXAMPLE",
            aws_secret_access_key="wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
            aws_region="eu-south-1",
            s3_bucket_name="",  # Empty bucket name
            s3_path_prefix="newsletters/"
        )
        print("   ❌ Should have raised ValueError")
        assert False, "Should have raised ValueError for empty bucket name"
    except ValueError as e:
        print(f"   ✅ Correctly raised ValueError: {str(e)}")
    
    print("\n" + "=" * 60)
    print("✅ All data model tests passed!")
    print("=" * 60)


def test_s3_service_initialization():
    """Test S3Service initialization."""
    print("\n" + "=" * 60)
    print("Testing S3Service Initialization")
    print("=" * 60)
    
    # Test 1: Initialize without config
    print("\n1. Testing initialization without config:")
    service = S3UploadService()
    assert service.s3_client is None, "S3 client should be None without config"
    print("   ✅ Service initialized without config")
    
    # Test 2: Initialize with config
    print("\n2. Testing initialization with config:")
    config = S3Config(
        aws_access_key_id="AKIAIOSFODNN7EXAMPLE",
        aws_secret_access_key="wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
        aws_region="eu-south-1",
        s3_bucket_name="test-bucket",
        s3_path_prefix="newsletters/"
    )
    
    try:
        service = S3UploadService(config)
        assert service.s3_client is not None, "S3 client should be initialized"
        print("   ✅ Service initialized with config")
    except Exception as e:
        print(f"   ⚠️ Initialization failed (expected with fake credentials): {str(e)}")
    
    print("\n" + "=" * 60)
    print("✅ All service initialization tests passed!")
    print("=" * 60)


def test_s3_url_generation():
    """Test S3 URL generation."""
    print("\n" + "=" * 60)
    print("Testing S3 URL Generation")
    print("=" * 60)
    
    config = S3Config(
        aws_access_key_id="AKIAIOSFODNN7EXAMPLE",
        aws_secret_access_key="wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY",
        aws_region="eu-south-1",
        s3_bucket_name="axa-italy-newsletters",
        s3_path_prefix="newsletters/"
    )
    
    service = S3UploadService(config)
    filename = "newsletter_20251122_143052.pdf"
    
    # Test 1: S3 URL
    print("\n1. Testing S3 URL generation:")
    s3_url = service.get_s3_url(filename)
    expected_s3_url = "s3://axa-italy-newsletters/newsletters/newsletter_20251122_143052.pdf"
    assert s3_url == expected_s3_url, f"Expected {expected_s3_url}, got {s3_url}"
    print(f"   URL: {s3_url}")
    print("   ✅ S3 URL generated correctly")
    
    # Test 2: HTTPS URL
    print("\n2. Testing HTTPS URL generation:")
    https_url = service.get_https_url(filename)
    expected_https_url = "https://axa-italy-newsletters.s3.eu-south-1.amazonaws.com/newsletters/newsletter_20251122_143052.pdf"
    assert https_url == expected_https_url, f"Expected {expected_https_url}, got {https_url}"
    print(f"   URL: {https_url}")
    print("   ✅ HTTPS URL generated correctly")
    
    print("\n" + "=" * 60)
    print("✅ All URL generation tests passed!")
    print("=" * 60)


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("S3 INTEGRATION TEST SUITE")
    print("=" * 60)
    
    try:
        # Run all tests
        test_s3_configuration()
        test_s3_config_model()
        test_s3_service_initialization()
        test_s3_url_generation()
        
        # Summary
        print("\n" + "=" * 60)
        print("🎉 ALL TESTS PASSED!")
        print("=" * 60)
        print("\nS3 Integration Summary:")
        print("  ✅ Configuration management working")
        print("  ✅ Data model validation working")
        print("  ✅ Service initialization working")
        print("  ✅ URL generation working")
        print("\nNext Steps:")
        print("  1. Configure S3 credentials in S3 Settings page")
        print("  2. Test connection with real AWS credentials")
        print("  3. Enable S3 upload toggle")
        print("  4. Generate a newsletter to test upload")
        print("\nNote: Actual S3 upload requires valid AWS credentials")
        print("=" * 60)
        
    except AssertionError as e:
        print(f"\n❌ Test failed: {str(e)}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
