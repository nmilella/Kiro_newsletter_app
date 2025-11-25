"""
Test script for local storage configuration.
"""
import sys
from pathlib import Path

# Add app directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.config_service import ConfigurationService


def test_local_storage_configuration():
    """Test local storage configuration management."""
    print("=" * 60)
    print("Testing Local Storage Configuration")
    print("=" * 60)
    
    config_service = ConfigurationService()
    
    # Test 1: Check default local storage status (should be enabled)
    print("\n1. Testing default local storage status:")
    local_enabled = config_service.get_local_storage_enabled()
    print(f"   Local Storage Enabled: {local_enabled}")
    assert local_enabled == True, "Local storage should be enabled by default"
    print("   ✅ Default status correct (enabled)")
    
    # Test 2: Check default local storage path
    print("\n2. Testing default local storage path:")
    local_path = config_service.get_local_storage_path()
    print(f"   Local Storage Path: {local_path}")
    assert local_path == 'pdfs', f"Expected 'pdfs', got '{local_path}'"
    print("   ✅ Default path correct ('pdfs')")
    
    # Test 3: Disable local storage
    print("\n3. Testing disable local storage:")
    success = config_service.set_local_storage_enabled(False)
    assert success, "Failed to disable local storage"
    local_enabled = config_service.get_local_storage_enabled()
    assert local_enabled == False, "Local storage should be disabled"
    print("   ✅ Local storage disabled successfully")
    
    # Test 4: Re-enable local storage
    print("\n4. Testing re-enable local storage:")
    success = config_service.set_local_storage_enabled(True)
    assert success, "Failed to enable local storage"
    local_enabled = config_service.get_local_storage_enabled()
    assert local_enabled == True, "Local storage should be enabled"
    print("   ✅ Local storage enabled successfully")
    
    # Test 5: Change local storage path
    print("\n5. Testing change local storage path:")
    new_path = "newsletters/2025"
    success = config_service.set_local_storage_path(new_path)
    assert success, "Failed to set local storage path"
    retrieved_path = config_service.get_local_storage_path()
    assert retrieved_path == new_path, f"Expected '{new_path}', got '{retrieved_path}'"
    print(f"   ✅ Path changed to: {retrieved_path}")
    
    # Test 6: Test invalid path (empty string)
    print("\n6. Testing invalid path (empty string):")
    success = config_service.set_local_storage_path("")
    assert not success, "Should have failed with empty path"
    print("   ✅ Correctly rejected empty path")
    
    # Test 7: Restore default path
    print("\n7. Testing restore default path:")
    success = config_service.set_local_storage_path("pdfs")
    assert success, "Failed to restore default path"
    retrieved_path = config_service.get_local_storage_path()
    assert retrieved_path == "pdfs", f"Expected 'pdfs', got '{retrieved_path}'"
    print("   ✅ Default path restored")
    
    print("\n" + "=" * 60)
    print("✅ All local storage configuration tests passed!")
    print("=" * 60)


def test_storage_combinations():
    """Test different storage combinations."""
    print("\n" + "=" * 60)
    print("Testing Storage Combinations")
    print("=" * 60)
    
    config_service = ConfigurationService()
    
    # Test 1: Both enabled (dual storage)
    print("\n1. Testing dual storage (local + S3):")
    config_service.set_local_storage_enabled(True)
    config_service.set_s3_upload_enabled(True)
    local = config_service.get_local_storage_enabled()
    s3 = config_service.get_s3_upload_enabled()
    print(f"   Local: {local}, S3: {s3}")
    assert local and s3, "Both should be enabled"
    print("   ✅ Dual storage configured")
    
    # Test 2: Local only
    print("\n2. Testing local storage only:")
    config_service.set_local_storage_enabled(True)
    config_service.set_s3_upload_enabled(False)
    local = config_service.get_local_storage_enabled()
    s3 = config_service.get_s3_upload_enabled()
    print(f"   Local: {local}, S3: {s3}")
    assert local and not s3, "Only local should be enabled"
    print("   ✅ Local only configured")
    
    # Test 3: S3 only
    print("\n3. Testing S3 storage only:")
    config_service.set_local_storage_enabled(False)
    config_service.set_s3_upload_enabled(True)
    local = config_service.get_local_storage_enabled()
    s3 = config_service.get_s3_upload_enabled()
    print(f"   Local: {local}, S3: {s3}")
    assert not local and s3, "Only S3 should be enabled"
    print("   ✅ S3 only configured")
    
    # Test 4: Both disabled (not recommended)
    print("\n4. Testing no storage (both disabled):")
    config_service.set_local_storage_enabled(False)
    config_service.set_s3_upload_enabled(False)
    local = config_service.get_local_storage_enabled()
    s3 = config_service.get_s3_upload_enabled()
    print(f"   Local: {local}, S3: {s3}")
    assert not local and not s3, "Both should be disabled"
    print("   ⚠️ No storage configured (not recommended)")
    
    # Restore defaults
    print("\n5. Restoring defaults:")
    config_service.set_local_storage_enabled(True)
    config_service.set_s3_upload_enabled(False)
    print("   ✅ Defaults restored (local enabled, S3 disabled)")
    
    print("\n" + "=" * 60)
    print("✅ All storage combination tests passed!")
    print("=" * 60)


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("LOCAL STORAGE CONFIGURATION TEST SUITE")
    print("=" * 60)
    
    try:
        # Run all tests
        test_local_storage_configuration()
        test_storage_combinations()
        
        # Summary
        print("\n" + "=" * 60)
        print("🎉 ALL TESTS PASSED!")
        print("=" * 60)
        print("\nLocal Storage Configuration Summary:")
        print("  ✅ Enable/disable local storage")
        print("  ✅ Configure storage path")
        print("  ✅ Path validation")
        print("  ✅ Storage combinations (local, S3, dual, none)")
        print("\nStorage Options:")
        print("  1. Local only: Fast, no cloud costs")
        print("  2. S3 only: Cloud backup, no local space used")
        print("  3. Dual storage: Best of both worlds (recommended)")
        print("  4. No storage: Not recommended (PDFs not saved)")
        print("\nNext Steps:")
        print("  1. Configure storage options in S3 Settings page")
        print("  2. Set custom local storage path if needed")
        print("  3. Generate a newsletter to test")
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
