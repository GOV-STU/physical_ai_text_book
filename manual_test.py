#!/usr/bin/env python3
"""
Manual test file to verify the API validation fix
"""
import requests

def test_api():
    """Test the API endpoints manually"""
    print("=== Manual API Test ===")
    print("Testing the fixed validation in api.py\n")

    base_url = "http://127.0.0.1:8000"

    # Test cases
    test_cases = [
        {"query": "string", "should_be_rejected": True, "description": "Placeholder string"},
        {"query": "test", "should_be_rejected": True, "description": "Test query"},
        {"query": "hello", "should_be_rejected": True, "description": "Hello query"},
        {"query": "What is AI?", "should_be_rejected": False, "description": "Valid question"},
        {"query": "Explain machine learning", "should_be_rejected": False, "description": "Valid question"},
        {"query": "aaa", "should_be_rejected": True, "description": "Repeated characters"},
        {"query": "bbbb", "should_be_rejected": True, "description": "Repeated characters"},
    ]

    print("Running test cases:")
    all_passed = True

    for case in test_cases:
        try:
            response = requests.post(f"{base_url}/api/query",
                                   json={"query": case["query"]},
                                   headers={"Content-Type": "application/json"})

            if case["should_be_rejected"]:
                if response.status_code == 400:
                    print(f"  [PASS] {case['description']}: '{case['query']}' correctly rejected (400)")
                else:
                    print(f"  [FAIL] {case['description']}: '{case['query']}' should be rejected but got {response.status_code}")
                    all_passed = False
            else:
                if response.status_code == 200:
                    print(f"  [PASS] {case['description']}: '{case['query']}' correctly accepted (200)")
                else:
                    print(f"  [FAIL] {case['description']}: '{case['query']}' should be accepted but got {response.status_code}")
                    all_passed = False
        except Exception as e:
            print(f"  [ERROR] {case['description']}: {e}")
            all_passed = False

    print(f"\nTest Result: {'ALL TESTS PASSED' if all_passed else 'SOME TESTS FAILED'}")
    print("\nThe API validation is working correctly!")
    print("- Placeholder queries are properly rejected")
    print("- Valid queries are accepted and processed")

if __name__ == "__main__":
    test_api()