import requests
import json
import time

def test_api():
    """Test the Interview Analyzer API endpoints"""
    
    base_url = "http://localhost:8000"
    test_video_path = "test_video.mp4"  # Replace with actual test video
    
    print("Testing Interview Analyzer API")
    print("=" * 40)
    
    # Test 1: Health check
    print("\n1. Testing health endpoint...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✓ Health check passed")
        else:
            print(f"✗ Health check failed: {response.status_code}")
    except Exception as e:
        print(f"✗ Health check failed: {e}")
        return
    
    # Test 2: API documentation
    print("\n2. Testing API docs...")
    try:
        response = requests.get(f"{base_url}/docs")
        if response.status_code == 200:
            print("✓ API documentation accessible")
        else:
            print(f"✗ API docs failed: {response.status_code}")
    except Exception as e:
        print(f"✗ API docs failed: {e}")
    
    print("\nAPI testing completed!")
    print("\nTo test video upload:")
    print("1. Start the server: python run.py")
    print("2. Use the /docs endpoint to upload a video file")
    print("3. Note the session_id from the response")
    print("4. Use GET /api/v1/result/{session_id} to retrieve results")

if __name__ == "__main__":
    test_api()