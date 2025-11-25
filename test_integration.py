"""
Integration Testing Script for Weekly Newsletter System
Tests Docker container startup, database initialization, volume mounts, and Streamlit accessibility.
"""

import subprocess
import time
import requests
import os
import sys
from pathlib import Path

def run_command(cmd, timeout=30):
    """Run a shell command and return output."""
    try:
        result = subprocess.run(
            cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return result.returncode, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return -1, "", "Command timed out"

def test_docker_compose_up():
    """Test: Start container with docker-compose"""
    print("\n" + "="*60)
    print("TEST 1: Container Startup with docker-compose")
    print("="*60)
    
    # Stop any existing containers
    print("Stopping any existing containers...")
    run_command("docker-compose down", timeout=30)
    
    # Start containers
    print("Starting containers...")
    code, stdout, stderr = run_command("docker-compose up -d", timeout=60)
    
    if code != 0:
        print(f"❌ FAILED: Could not start container")
        print(f"Error: {stderr}")
        return False
    
    print("✅ PASSED: Container started successfully")
    
    # Wait for container to be ready
    print("Waiting for container to initialize...")
    time.sleep(10)
    
    return True

def test_database_initialization():
    """Test: Database initialization"""
    print("\n" + "="*60)
    print("TEST 2: Database Initialization")
    print("="*60)
    
    # Check if database file exists
    db_path = Path("data/newsletter.db")
    
    if not db_path.exists():
        print("❌ FAILED: Database file not created")
        return False
    
    print(f"✅ PASSED: Database file exists at {db_path}")
    print(f"   Size: {db_path.stat().st_size} bytes")
    
    return True

def test_volume_mounts():
    """Test: Volume mounts for data and PDF persistence"""
    print("\n" + "="*60)
    print("TEST 3: Volume Mounts")
    print("="*60)
    
    # Check data directory
    data_dir = Path("data")
    if not data_dir.exists():
        print("❌ FAILED: Data directory not found")
        return False
    
    print(f"✅ PASSED: Data directory exists")
    
    # Check PDFs directory
    pdfs_dir = Path("pdfs")
    if not pdfs_dir.exists():
        print("❌ FAILED: PDFs directory not found")
        return False
    
    print(f"✅ PASSED: PDFs directory exists")
    print(f"   PDF count: {len(list(pdfs_dir.glob('*.pdf')))}")
    
    return True

def test_streamlit_accessibility():
    """Test: Streamlit frontend accessibility on port 8501"""
    print("\n" + "="*60)
    print("TEST 4: Streamlit Frontend Accessibility")
    print("="*60)
    
    max_retries = 30
    retry_delay = 2
    
    for i in range(max_retries):
        try:
            response = requests.get("http://localhost:8501", timeout=5)
            if response.status_code == 200:
                print(f"✅ PASSED: Streamlit accessible on port 8501")
                print(f"   Status code: {response.status_code}")
                print(f"   Response time: {response.elapsed.total_seconds():.2f}s")
                return True
        except requests.exceptions.RequestException as e:
            if i < max_retries - 1:
                print(f"   Retry {i+1}/{max_retries}: Waiting for Streamlit...")
                time.sleep(retry_delay)
            else:
                print(f"❌ FAILED: Could not connect to Streamlit after {max_retries} attempts")
                print(f"   Error: {str(e)}")
                return False
    
    return False

def test_container_health():
    """Test: Container health check"""
    print("\n" + "="*60)
    print("TEST 5: Container Health Check")
    print("="*60)
    
    code, stdout, stderr = run_command("docker ps --filter name=newsletter-system --format '{{.Status}}'")
    
    if code != 0 or not stdout:
        print("❌ FAILED: Container not running")
        return False
    
    print(f"✅ PASSED: Container is running")
    print(f"   Status: {stdout.strip()}")
    
    return True

def cleanup():
    """Stop containers"""
    print("\n" + "="*60)
    print("CLEANUP: Stopping containers")
    print("="*60)
    
    run_command("docker-compose down", timeout=30)
    print("✅ Containers stopped")

def main():
    """Run all integration tests"""
    print("\n" + "="*60)
    print("WEEKLY NEWSLETTER SYSTEM - INTEGRATION TESTS")
    print("="*60)
    
    results = []
    
    try:
        # Run tests
        results.append(("Container Startup", test_docker_compose_up()))
        results.append(("Database Initialization", test_database_initialization()))
        results.append(("Volume Mounts", test_volume_mounts()))
        results.append(("Streamlit Accessibility", test_streamlit_accessibility()))
        results.append(("Container Health", test_container_health()))
        
        # Print summary
        print("\n" + "="*60)
        print("TEST SUMMARY")
        print("="*60)
        
        passed = sum(1 for _, result in results if result)
        total = len(results)
        
        for test_name, result in results:
            status = "✅ PASSED" if result else "❌ FAILED"
            print(f"{status}: {test_name}")
        
        print(f"\nTotal: {passed}/{total} tests passed")
        
        if passed == total:
            print("\n🎉 ALL INTEGRATION TESTS PASSED!")
            return 0
        else:
            print(f"\n⚠️  {total - passed} test(s) failed")
            return 1
            
    except KeyboardInterrupt:
        print("\n\n⚠️  Tests interrupted by user")
        return 1
    finally:
        # Always cleanup
        cleanup()

if __name__ == "__main__":
    sys.exit(main())
