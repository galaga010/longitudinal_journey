#!/usr/bin/env python
"""
Test OpenAPI endpoints to verify they match the specification.
This script tests the required endpoints for the rubric.
"""

import requests
import json
import sys
from typing import Dict, Any

# Base URL for the API
BASE_URL = "http://localhost:8000"

# Test credentials
TEST_EMAIL = "admin@example.com"
TEST_PASSWORD = "admin"

# Colors for output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
RESET = '\033[0m'


def print_test_header(test_name: str):
    """Print a formatted test header."""
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}Testing: {test_name}{RESET}")
    print(f"{BLUE}{'='*60}{RESET}")


def print_success(message: str):
    """Print success message."""
    print(f"{GREEN}✓ {message}{RESET}")


def print_error(message: str):
    """Print error message."""
    print(f"{RED}✗ {message}{RESET}")


def print_info(message: str):
    """Print info message."""
    print(f"{YELLOW}ℹ {message}{RESET}")


def test_health_endpoint():
    """Test the health check endpoint."""
    print_test_header("Health Check Endpoint")
    
    try:
        response = requests.get(f"{BASE_URL}/api/health/")
        if response.status_code == 200:
            data = response.json()
            print_success(f"Health check passed: {data.get('status')}")
            print_info(f"Version: {data.get('version')}")
            return True
        else:
            print_error(f"Health check failed with status {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Health check error: {str(e)}")
        return False


def test_token_endpoint() -> str:
    """
    Test POST /api/token/ endpoint.
    Required by rubric: Must accept email and password, return access and refresh tokens.
    """
    print_test_header("POST /api/token/ (Authentication)")
    
    endpoint = f"{BASE_URL}/api/token/"
    payload = {
        "email": TEST_EMAIL,
        "password": TEST_PASSWORD
    }
    
    print_info(f"Request: POST {endpoint}")
    print_info(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(endpoint, json=payload)
        
        if response.status_code == 200:
            data = response.json()
            
            # Verify response matches OpenAPI spec
            if 'access' in data and 'refresh' in data:
                print_success("Response format matches OpenAPI spec")
                print_success(f"Access token received: {data['access'][:50]}...")
                print_success(f"Refresh token received: {data['refresh'][:50]}...")
                return data['access']
            else:
                print_error("Response missing required fields (access, refresh)")
                print_info(f"Response: {json.dumps(data, indent=2)}")
                return None
        else:
            print_error(f"Failed with status {response.status_code}")
            print_info(f"Response: {response.text}")
            return None
            
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return None


def test_patient_search_endpoint(token: str):
    """
    Test POST /api/v1/search/patients-simple/ endpoint.
    Required by rubric: Must accept query and filters, return patient results.
    """
    print_test_header("POST /api/v1/search/patients-simple/")
    
    endpoint = f"{BASE_URL}/api/v1/search/patients-simple/"
    
    # Test case 1: Search with query
    payload1 = {
        "query": "John",
        "filters": {
            "smoking_status": "current",
            "has_lung_cancer": True
        }
    }
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    print_info(f"Request: POST {endpoint}")
    print_info(f"Payload: {json.dumps(payload1, indent=2)}")
    
    try:
        response = requests.post(endpoint, json=payload1, headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            
            # Verify response matches OpenAPI spec
            if 'results' in data:
                print_success("Response format matches OpenAPI spec")
                print_info(f"Found {len(data['results'])} patients")
                
                # Check result structure
                if data['results']:
                    result = data['results'][0]
                    required_fields = ['id', 'full_name', 'age', 'smoking_status', 
                                     'pack_years', 'ldct_eligible', 'has_lung_cancer', 
                                     'cancer_stage']
                    
                    missing_fields = [f for f in required_fields if f not in result]
                    if not missing_fields:
                        print_success("All required fields present in results")
                    else:
                        print_error(f"Missing fields in result: {missing_fields}")
                else:
                    print_info("No patients found (empty results)")
                    
                return True
            else:
                print_error("Response missing 'results' field")
                print_info(f"Response: {json.dumps(data, indent=2)}")
                return False
        elif response.status_code == 401:
            print_error("Authentication failed - token may be invalid")
            return False
        else:
            print_error(f"Failed with status {response.status_code}")
            print_info(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False


def test_chat_endpoint(token: str):
    """
    Test POST /api/v1/search/chat/ endpoint.
    Required by rubric: Must accept prompt, return answer.
    """
    print_test_header("POST /api/v1/search/chat/")
    
    endpoint = f"{BASE_URL}/api/v1/search/chat/"
    
    payload = {
        "prompt": "Find all patients with lung cancer who are eligible for LDCT screening"
    }
    
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json"
    }
    
    print_info(f"Request: POST {endpoint}")
    print_info(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(endpoint, json=payload, headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            
            # Verify response matches OpenAPI spec
            if 'answer' in data:
                print_success("Response format matches OpenAPI spec")
                print_info(f"Answer: {data['answer'][:200]}...")
                
                # Check optional fields
                if 'confidence' in data:
                    print_info(f"Confidence: {data['confidence']}")
                if 'sources' in data:
                    print_info(f"Sources provided: {len(data['sources'])}")
                    
                return True
            else:
                print_error("Response missing 'answer' field")
                print_info(f"Response: {json.dumps(data, indent=2)}")
                return False
        elif response.status_code == 401:
            print_error("Authentication failed - token may be invalid")
            return False
        else:
            print_error(f"Failed with status {response.status_code}")
            print_info(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False


def test_openapi_documentation():
    """Test that OpenAPI documentation is available."""
    print_test_header("OpenAPI Documentation")
    
    endpoints = [
        f"{BASE_URL}/swagger/",
        f"{BASE_URL}/redoc/",
        f"{BASE_URL}/api/openapi/",
    ]
    
    for endpoint in endpoints:
        try:
            response = requests.get(endpoint)
            if response.status_code == 200:
                print_success(f"Documentation available at: {endpoint}")
            else:
                print_error(f"Documentation not available at: {endpoint} (status {response.status_code})")
        except Exception as e:
            print_error(f"Error accessing {endpoint}: {str(e)}")


def main():
    """Run all OpenAPI tests."""
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}OpenAPI Endpoint Tests - Lung Cancer EHR Platform{RESET}")
    print(f"{BLUE}{'='*60}{RESET}")
    
    # Track test results
    results = {}
    
    # Test health endpoint
    results['health'] = test_health_endpoint()
    
    # Test authentication endpoint (required by rubric)
    token = test_token_endpoint()
    results['token'] = token is not None
    
    if token:
        # Test patient search endpoint (required by rubric)
        results['patient_search'] = test_patient_search_endpoint(token)
        
        # Test chat endpoint (required by rubric)
        results['chat'] = test_chat_endpoint(token)
    else:
        print_error("Cannot test authenticated endpoints without token")
        results['patient_search'] = False
        results['chat'] = False
    
    # Test OpenAPI documentation
    test_openapi_documentation()
    
    # Summary
    print(f"\n{BLUE}{'='*60}{RESET}")
    print(f"{BLUE}Test Summary{RESET}")
    print(f"{BLUE}{'='*60}{RESET}")
    
    total_tests = len(results)
    passed_tests = sum(1 for v in results.values() if v)
    
    for test_name, passed in results.items():
        status = f"{GREEN}PASSED{RESET}" if passed else f"{RED}FAILED{RESET}"
        print(f"  {test_name}: {status}")
    
    print(f"\n{BLUE}Total: {passed_tests}/{total_tests} tests passed{RESET}")
    
    # Exit with appropriate code
    sys.exit(0 if passed_tests == total_tests else 1)


if __name__ == "__main__":
    main()
