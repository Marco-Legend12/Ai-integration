import requests
import json

def test_backend():
    """Test basic backend functionality"""
    base_url = "http://localhost:8000"
    
    print("Testing AI Interview Analyzer Backend")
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
    
    # Test 2: Start interview
    print("\n2. Testing interview creation...")
    interview_data = {
        "candidate_name": "John Doe",
        "position": "Software Engineer",
        "company": "Tech Corp"
    }
    
    try:
        response = requests.post(f"{base_url}/api/v1/interview/start", json=interview_data)
        if response.status_code == 200:
            session_data = response.json()
            session_id = session_data["id"]
            print(f"✓ Interview created with ID: {session_id}")
        else:
            print(f"✗ Interview creation failed: {response.status_code}")
            return
    except Exception as e:
        print(f"✗ Interview creation failed: {e}")
        return
    
    # Test 3: Get interview
    print("\n3. Testing interview retrieval...")
    try:
        response = requests.get(f"{base_url}/api/v1/interview/{session_id}")
        if response.status_code == 200:
            print("✓ Interview retrieval passed")
        else:
            print(f"✗ Interview retrieval failed: {response.status_code}")
    except Exception as e:
        print(f"✗ Interview retrieval failed: {e}")
    
    # Test 4: List interviews
    print("\n4. Testing interview listing...")
    try:
        response = requests.get(f"{base_url}/api/v1/interview/")
        if response.status_code == 200:
            interviews = response.json()
            print(f"✓ Interview listing passed ({len(interviews)} interviews found)")
        else:
            print(f"✗ Interview listing failed: {response.status_code}")
    except Exception as e:
        print(f"✗ Interview listing failed: {e}")
    
    print("\n" + "=" * 40)
    print("Backend tests completed!")

if __name__ == "__main__":
    test_backend()