import requests
import sys
import json
from datetime import datetime

class NyayaSathiAPITester:
    def __init__(self, base_url="https://lawbot-nepal.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0

    def run_test(self, name, method, endpoint, expected_status, data=None, timeout=30):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}" if endpoint else self.base_url
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=timeout)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=timeout)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response keys: {list(response_data.keys()) if isinstance(response_data, dict) else 'Non-dict response'}")
                    return True, response_data
                except:
                    return True, response.text
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:200]}...")
                return False, {}

        except requests.exceptions.Timeout:
            print(f"❌ Failed - Request timed out after {timeout} seconds")
            return False, {}
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test the root API endpoint"""
        return self.run_test("Root API Endpoint", "GET", "", 200)

    def test_legal_database(self):
        """Test the legal database endpoint"""
        success, response = self.run_test("Legal Database", "GET", "legal-database", 200)
        if success and isinstance(response, dict):
            total_docs = response.get('total_documents', 0)
            documents = response.get('documents', [])
            print(f"   Found {total_docs} legal documents")
            if documents:
                print(f"   Sample document: {documents[0].get('source_title', 'Unknown')}")
        return success, response

    def test_query_birth_certificate(self):
        """Test query about birth certificate requirements"""
        query_data = {
            "query": "What documents are required for birth certificate registration?",
            "language_preference": "en"
        }
        success, response = self.run_test(
            "Birth Certificate Query", 
            "POST", 
            "query", 
            200, 
            data=query_data,
            timeout=45  # Longer timeout for LLM processing
        )
        
        if success and isinstance(response, dict):
            required_fields = ['answer', 'quotes', 'citations', 'disclaimer']
            missing_fields = [field for field in required_fields if field not in response]
            if missing_fields:
                print(f"   ⚠️  Missing fields: {missing_fields}")
            else:
                print(f"   ✅ All required fields present")
                print(f"   Answer length: {len(response.get('answer', ''))}")
                print(f"   Quotes count: {len(response.get('quotes', []))}")
                print(f"   Citations count: {len(response.get('citations', []))}")
        
        return success, response

    def test_query_right_to_information(self):
        """Test query about right to information"""
        query_data = {
            "query": "What are the rights to information in Nepal?",
            "language_preference": "en"
        }
        success, response = self.run_test(
            "Right to Information Query", 
            "POST", 
            "query", 
            200, 
            data=query_data,
            timeout=45
        )
        return success, response

    def test_query_privacy_rights(self):
        """Test query about privacy rights"""
        query_data = {
            "query": "What is the right to privacy in Nepal constitution?",
            "language_preference": "en"
        }
        success, response = self.run_test(
            "Privacy Rights Query", 
            "POST", 
            "query", 
            200, 
            data=query_data,
            timeout=45
        )
        return success, response

    def test_history_endpoint(self):
        """Test the history endpoint"""
        success, response = self.run_test("Query History", "GET", "history?limit=5", 200)
        if success and isinstance(response, list):
            print(f"   Found {len(response)} history items")
            if response:
                print(f"   Latest query: {response[0].get('query', 'Unknown')[:50]}...")
        return success, response

    def test_invalid_query(self):
        """Test with empty query"""
        query_data = {
            "query": "",
            "language_preference": "en"
        }
        # This might return 200 with error message or 400, both are acceptable
        success, response = self.run_test(
            "Empty Query Test", 
            "POST", 
            "query", 
            200,  # Expecting 200 as the API might handle empty queries gracefully
            data=query_data,
            timeout=30
        )
        return success, response

def main():
    print("🚀 Starting NyayaSathi Nepal Law RAG API Tests")
    print("=" * 60)
    
    tester = NyayaSathiAPITester()
    
    # Test sequence
    tests = [
        ("Root Endpoint", tester.test_root_endpoint),
        ("Legal Database", tester.test_legal_database),
        ("Birth Certificate Query", tester.test_query_birth_certificate),
        ("Right to Information Query", tester.test_query_right_to_information),
        ("Privacy Rights Query", tester.test_query_privacy_rights),
        ("Query History", tester.test_history_endpoint),
        ("Invalid Query Handling", tester.test_invalid_query),
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        try:
            success, response = test_func()
            results[test_name] = {"success": success, "response": response}
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {str(e)}")
            results[test_name] = {"success": False, "error": str(e)}
    
    # Print summary
    print("\n" + "=" * 60)
    print("📊 TEST SUMMARY")
    print("=" * 60)
    print(f"Tests run: {tester.tests_run}")
    print(f"Tests passed: {tester.tests_passed}")
    print(f"Success rate: {(tester.tests_passed/tester.tests_run*100):.1f}%")
    
    print("\n📋 DETAILED RESULTS:")
    for test_name, result in results.items():
        status = "✅ PASS" if result["success"] else "❌ FAIL"
        print(f"  {status} - {test_name}")
        if not result["success"] and "error" in result:
            print(f"    Error: {result['error']}")
    
    # Check critical functionality
    critical_tests = ["Legal Database", "Birth Certificate Query", "Query History"]
    critical_failures = [test for test in critical_tests if not results.get(test, {}).get("success", False)]
    
    if critical_failures:
        print(f"\n⚠️  CRITICAL FAILURES: {critical_failures}")
        return 1
    else:
        print(f"\n✅ All critical tests passed!")
        return 0

if __name__ == "__main__":
    sys.exit(main())