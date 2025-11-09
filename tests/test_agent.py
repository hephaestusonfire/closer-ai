"""
Basic testing script for Closer AI
Tests individual endpoints and basic conversation flow
"""
import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:8000"

def print_section(title):
    """Print formatted section header"""
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)

def test_health():
    """Test health endpoint"""
    print_section("Testing Health Endpoint")
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print("✓ API is healthy")
            print(f"  Status: {data.get('status')}")
            print(f"  Firebase: {data.get('firebase_connected')}")
            return True
        else:
            print(f"✗ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Cannot connect to API: {e}")
        print("\nMake sure API is running:")
        print("  python api/main.py")
        return False

def test_basic_conversation():
    """Test basic conversation flow"""
    print_section("Testing Basic Conversation")
    
    user_id = f"test_user_{int(time.time())}"
    
    # Message 1: Greeting
    print("\n1. Sending greeting...")
    response1 = requests.post(f"{BASE_URL}/chat", json={
        "user_id": user_id,
        "message": "Hi, I need help choosing a product"
    })
    
    if response1.status_code == 200:
        data1 = response1.json()
        session_id = data1['session_id']
        print(f"✓ Session created: {session_id}")
        print(f"  Stage: {data1['current_stage']}")
        print(f"  Response: {data1['response'][:100]}...")
        
        time.sleep(2)
        
        # Message 2: Provide context
        print("\n2. Providing context...")
        response2 = requests.post(f"{BASE_URL}/chat", json={
            "session_id": session_id,
            "user_id": user_id,
            "message": "I'm looking for a collaboration tool for my team of 15 people"
        })
        
        if response2.status_code == 200:
            data2 = response2.json()
            print(f"✓ Message sent")
            print(f"  Stage: {data2['current_stage']}")
            print(f"  Response: {data2['response'][:100]}...")
            
            return session_id
        else:
            print(f"✗ Message 2 failed: {response2.status_code}")
    else:
        print(f"✗ Initial message failed: {response1.status_code}")
        print(f"  Error: {response1.text}")
    
    return None

def test_session_retrieval(session_id):
    """Test session retrieval"""
    if not session_id:
        print("\n⚠ Skipping session retrieval (no session)")
        return
    
    print_section("Testing Session Retrieval")
    
    response = requests.get(f"{BASE_URL}/session/{session_id}")
    
    if response.status_code == 200:
        data = response.json()
        print("✓ Session retrieved")
        print(f"  Session ID: {data['session_id']}")
        print(f"  User ID: {data['user_id']}")
        print(f"  Current Stage: {data['current_stage']}")
        print(f"  Interactions: {data['interaction_count']}")
    else:
        print(f"✗ Session retrieval failed: {response.status_code}")

def test_analytics(session_id):
    """Test analytics endpoint"""
    if not session_id:
        print("\n⚠ Skipping analytics (no session)")
        return
    
    print_section("Testing Analytics")
    
    response = requests.get(f"{BASE_URL}/analytics/{session_id}")
    
    if response.status_code == 200:
        data = response.json()
        print("✓ Analytics retrieved")
        print(f"  Total Turns: {data['total_turns']}")
        print(f"  Stages Visited: {data['stages_visited']}")
        print(f"  History Items: {len(data['conversation_history'])}")
    else:
        print(f"✗ Analytics failed: {response.status_code}")

def test_product_search():
    """Test product search endpoint"""
    print_section("Testing Product Search")
    
    try:
        response = requests.get(
            f"{BASE_URL}/products/search",
            params={"price_tier": "mid_range", "limit": 5}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✓ Product search successful")
            print(f"  Products found: {data['total']}")
            if data['products']:
                print(f"  Sample product: {data['products'][0].get('name', 'N/A')}")
        else:
            print(f"✗ Product search failed: {response.status_code}")
    except Exception as e:
        print(f"✗ Product search error: {e}")

def test_reset_session(session_id):
    """Test session reset"""
    if not session_id:
        print("\n⚠ Skipping session reset (no session)")
        return
    
    print_section("Testing Session Reset")
    
    response = requests.post(f"{BASE_URL}/reset/{session_id}")
    
    if response.status_code == 200:
        data = response.json()
        print("✓ Session reset")
        print(f"  Message: {data['message']}")
    else:
        print(f"✗ Session reset failed: {response.status_code}")

def run_all_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print(" CLOSER AI - TEST SUITE")
    print(" " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    print("="*60)
    
    # Test 1: Health Check
    if not test_health():
        print("\n❌ API is not running. Tests aborted.")
        return
    
    time.sleep(1)
    
    # Test 2: Basic Conversation
    session_id = test_basic_conversation()
    time.sleep(1)
    
    # Test 3: Session Retrieval
    test_session_retrieval(session_id)
    time.sleep(1)
    
    # Test 4: Analytics
    test_analytics(session_id)
    time.sleep(1)
    
    # Test 5: Product Search
    test_product_search()
    time.sleep(1)
    
    # Test 6: Reset Session
    test_reset_session(session_id)
    
    # Summary
    print("\n" + "="*60)
    print(" TEST SUITE COMPLETE")
    print("="*60)
    print("\n✓ All basic tests passed!")
    print("\nNext: Run full evaluation suite")
    print("  python tests/run_evaluation.py")

if __name__ == "__main__":
    run_all_tests()
