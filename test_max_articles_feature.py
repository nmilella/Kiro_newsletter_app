"""
Test script for the max articles per newsletter feature.
"""
import sys
from pathlib import Path

# Add app directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

from app.services.config_service import ConfigurationService


def test_max_articles_feature():
    """Test the max articles configuration feature."""
    print("Testing max articles per newsletter feature...")
    print("=" * 60)
    
    config_service = ConfigurationService()
    
    # Test 1: Get default value
    print("\n1. Testing default value:")
    default_value = config_service.get_max_articles_per_newsletter()
    print(f"   Default max articles: {default_value}")
    assert default_value == 5, f"Expected default value 5, got {default_value}"
    print("   ✅ Default value is correct (5)")
    
    # Test 2: Set new value
    print("\n2. Testing setting new value:")
    new_value = 10
    success = config_service.set_max_articles_per_newsletter(new_value)
    assert success, "Failed to set new value"
    print(f"   ✅ Successfully set max articles to {new_value}")
    
    # Test 3: Verify new value persists
    print("\n3. Testing value persistence:")
    retrieved_value = config_service.get_max_articles_per_newsletter()
    assert retrieved_value == new_value, f"Expected {new_value}, got {retrieved_value}"
    print(f"   ✅ Value persisted correctly: {retrieved_value}")
    
    # Test 4: Test invalid value (should fail)
    print("\n4. Testing invalid value (0):")
    success = config_service.set_max_articles_per_newsletter(0)
    assert not success, "Should have failed with value 0"
    print("   ✅ Correctly rejected invalid value (0)")
    
    # Test 5: Test invalid value (negative)
    print("\n5. Testing invalid value (-5):")
    success = config_service.set_max_articles_per_newsletter(-5)
    assert not success, "Should have failed with negative value"
    print("   ✅ Correctly rejected invalid value (-5)")
    
    # Test 6: Restore default value
    print("\n6. Restoring default value:")
    success = config_service.set_max_articles_per_newsletter(5)
    assert success, "Failed to restore default value"
    final_value = config_service.get_max_articles_per_newsletter()
    assert final_value == 5, f"Expected 5, got {final_value}"
    print("   ✅ Default value restored successfully")
    
    print("\n" + "=" * 60)
    print("✅ All tests passed!")
    print("\nFeature Summary:")
    print("  - Default value: 5 articles")
    print("  - Configurable via Dashboard UI")
    print("  - Validates input (must be > 0)")
    print("  - Persists to database")
    print("  - Used by Newsletter Generation Service")


if __name__ == "__main__":
    try:
        test_max_articles_feature()
    except AssertionError as e:
        print(f"\n❌ Test failed: {str(e)}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
