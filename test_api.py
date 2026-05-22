"""
API Testing Script
Tests all endpoints of the Plant Disease Detection System
"""
import requests
import json
import time
from pathlib import Path

BASE_URL = 'http://127.0.0.1:5000'

def test_health():
    """Test health check endpoint"""
    print("\n📡 Testing /health endpoint...")
    try:
        response = requests.get(f'{BASE_URL}/health')
        print(f"✓ Status: {response.status_code}")
        print(f"✓ Response: {json.dumps(response.json(), indent=2)}")
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_info():
    """Test info endpoint"""
    print("\n📡 Testing /info endpoint...")
    try:
        response = requests.get(f'{BASE_URL}/info')
        print(f"✓ Status: {response.status_code}")
        print(f"✓ Response: {json.dumps(response.json(), indent=2)}")
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_predict():
    """Test prediction endpoint"""
    print("\n📡 Testing /predict endpoint...")
    test_image = Path('test_leaf.jpg')
    
    if not test_image.exists():
        print("✗ test_leaf.jpg not found. Generating sample image...")
        from PIL import Image
        import numpy as np
        img = Image.fromarray(np.random.randint(0, 255, (224, 224, 3), dtype=np.uint8))
        img.save('test_leaf.jpg')
        print("✓ Sample image created")
    
    try:
        with open('test_leaf.jpg', 'rb') as f:
            files = {'file': f}
            response = requests.post(f'{BASE_URL}/predict', files=files)
        print(f"✓ Status: {response.status_code}")
        print(f"✓ Response: {json.dumps(response.json(), indent=2)}")
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_stats():
    """Test stats endpoint"""
    print("\n📡 Testing /stats endpoint...")
    try:
        response = requests.get(f'{BASE_URL}/stats')
        print(f"✓ Status: {response.status_code}")
        print(f"✓ Response: {json.dumps(response.json(), indent=2)}")
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def test_predictions_history():
    """Test predictions history endpoint"""
    print("\n📡 Testing /predictions endpoint...")
    try:
        response = requests.get(f'{BASE_URL}/predictions?limit=5')
        print(f"✓ Status: {response.status_code}")
        data = response.json()
        print(f"✓ Recent predictions: {len(data)} items")
        if data:
            print(f"✓ Latest: {json.dumps(data[-1], indent=2)}")
        return True
    except Exception as e:
        print(f"✗ Error: {e}")
        return False

def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("🧪 Plant Disease Detection System - API Test Suite")
    print("="*60)
    print(f"Base URL: {BASE_URL}")
    
    # Wait for server to be ready
    print("\n⏳ Waiting for server to be ready...")
    for i in range(10):
        try:
            requests.get(f'{BASE_URL}/health', timeout=2)
            print("✓ Server is ready!")
            break
        except:
            if i < 9:
                print(f"  Attempt {i+1}/10... retrying...")
                time.sleep(1)
            else:
                print("✗ Server not responding. Make sure it's running on port 5000.")
                return
    
    # Run tests
    results = {
        'Health Check': test_health(),
        'System Info': test_info(),
        'Prediction': test_predict(),
        'Statistics': test_stats(),
        'Prediction History': test_predictions_history()
    }
    
    # Summary
    print("\n" + "="*60)
    print("📊 Test Summary")
    print("="*60)
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    print(f"\n✓ Passed: {passed}/{total}")
    for name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"  {status} - {name}")
    
    if passed == total:
        print("\n🎉 All tests passed!")
    else:
        print(f"\n⚠️  {total - passed} test(s) failed")
    print("="*60 + "\n")

if __name__ == '__main__':
    main()
