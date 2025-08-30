import requests
import sys
import json
import io
from datetime import datetime

class EnhancedNyayaSathiAPITester:
    def __init__(self, base_url="https://lawbot-nepal.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.created_document_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, files=None, timeout=30):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}" if endpoint else self.base_url
        headers = {'Content-Type': 'application/json'} if not files else {}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=timeout)
            elif method == 'POST':
                if files:
                    response = requests.post(url, files=files, timeout=timeout)
                else:
                    response = requests.post(url, json=data, headers=headers, timeout=timeout)
            elif method == 'PUT':
                response = requests.put(url, json=data, headers=headers, timeout=timeout)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=timeout)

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
                print(f"   Response: {response.text[:300]}...")
                return False, {}

        except requests.exceptions.Timeout:
            print(f"❌ Failed - Request timed out after {timeout} seconds")
            return False, {}
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_get_domains(self):
        """Test getting legal domains"""
        success, response = self.run_test("Get Legal Domains", "GET", "domains", 200)
        if success and isinstance(response, dict):
            domains = response.get('domains', [])
            print(f"   Found {len(domains)} legal domains")
            if domains:
                print(f"   Sample domains: {domains[:3]}")
        return success, response

    def test_get_document_types(self):
        """Test getting document types"""
        success, response = self.run_test("Get Document Types", "GET", "document-types", 200)
        if success and isinstance(response, dict):
            doc_types = response.get('document_types', [])
            print(f"   Found {len(doc_types)} document types")
            if doc_types:
                print(f"   Sample types: {doc_types[:3]}")
        return success, response

    def test_get_statistics(self):
        """Test getting database statistics"""
        success, response = self.run_test("Get Statistics", "GET", "statistics", 200)
        if success and isinstance(response, dict):
            total_docs = response.get('total_documents', 0)
            active_docs = response.get('active_documents', 0)
            by_domain = response.get('by_domain', [])
            by_type = response.get('by_document_type', [])
            print(f"   Total documents: {total_docs}")
            print(f"   Active documents: {active_docs}")
            print(f"   Domains with docs: {len(by_domain)}")
            print(f"   Document types with docs: {len(by_type)}")
        return success, response

    def test_get_legal_documents(self):
        """Test getting legal documents with filters"""
        success, response = self.run_test("Get Legal Documents", "GET", "legal-documents?limit=10", 200)
        if success and isinstance(response, list):
            print(f"   Retrieved {len(response)} documents")
            if response:
                doc = response[0]
                print(f"   Sample document: {doc.get('source_title', 'Unknown')}")
                print(f"   Legal domain: {doc.get('legal_domain', 'Unknown')}")
        return success, response

    def test_get_legal_documents_with_filters(self):
        """Test getting legal documents with domain filter"""
        success, response = self.run_test(
            "Get Legal Documents (Constitutional Law)", 
            "GET", 
            "legal-documents?domain=Constitutional Law&limit=5", 
            200
        )
        if success and isinstance(response, list):
            print(f"   Retrieved {len(response)} constitutional law documents")
            for doc in response:
                if doc.get('legal_domain') != 'Constitutional Law':
                    print(f"   ⚠️  Filter issue: Found {doc.get('legal_domain')} document")
                    break
            else:
                print(f"   ✅ All documents match filter")
        return success, response

    def test_create_legal_document(self):
        """Test creating a new legal document"""
        test_document = {
            "source_title": "Test Legal Document",
            "act_or_rule": "Test Act 2024",
            "article_or_section": "Section 1",
            "gazette_issue_and_date": "Test Gazette 2024/1/1",
            "language": "en",
            "text_snippet": "This is a test legal document for API testing purposes. It contains sample legal text to verify document creation functionality.",
            "url": "https://test.example.com/test-document",
            "tags": ["test", "api", "document"],
            "legal_domain": "Administrative Law",
            "document_type": "Act",
            "effective_date": "2024-01-01",
            "status": "active"
        }
        
        success, response = self.run_test(
            "Create Legal Document", 
            "POST", 
            "legal-documents", 
            200, 
            data=test_document
        )
        
        if success and isinstance(response, dict):
            self.created_document_id = response.get('id')
            print(f"   Created document ID: {self.created_document_id}")
            print(f"   Document title: {response.get('source_title')}")
        
        return success, response

    def test_update_legal_document(self):
        """Test updating a legal document"""
        if not self.created_document_id:
            print("   ⚠️  Skipping update test - no document ID available")
            return False, {}
        
        update_data = {
            "source_title": "Updated Test Legal Document",
            "act_or_rule": "Updated Test Act 2024",
            "article_or_section": "Section 1 (Updated)",
            "gazette_issue_and_date": "Updated Test Gazette 2024/1/1",
            "language": "en",
            "text_snippet": "This is an updated test legal document for API testing purposes. The content has been modified to verify update functionality.",
            "url": "https://test.example.com/updated-test-document",
            "tags": ["test", "api", "document", "updated"],
            "legal_domain": "Administrative Law",
            "document_type": "Act",
            "effective_date": "2024-01-01",
            "status": "active"
        }
        
        success, response = self.run_test(
            "Update Legal Document", 
            "PUT", 
            f"legal-documents/{self.created_document_id}", 
            200, 
            data=update_data
        )
        
        if success and isinstance(response, dict):
            print(f"   Updated document title: {response.get('source_title')}")
            print(f"   Updated tags: {response.get('tags')}")
        
        return success, response

    def test_advanced_search(self):
        """Test advanced search functionality"""
        search_params = {
            "query": "constitution",
            "legal_domain": "Constitutional Law",
            "limit": 5
        }
        
        success, response = self.run_test(
            "Advanced Search", 
            "POST", 
            "search", 
            200, 
            data=search_params
        )
        
        if success and isinstance(response, dict):
            results = response.get('results', [])
            total = response.get('total', 0)
            print(f"   Found {total} search results")
            if results:
                print(f"   First result: {results[0].get('source_title', 'Unknown')}")
                # Check if relevance scoring is working
                if 'relevance_score' in results[0]:
                    print(f"   Relevance score: {results[0]['relevance_score']}")
        
        return success, response

    def test_bulk_import_json(self):
        """Test bulk import with JSON file"""
        # Create sample JSON data
        sample_documents = [
            {
                "source_title": "Bulk Import Test Document 1",
                "act_or_rule": "Bulk Test Act 2024",
                "article_or_section": "Section 1",
                "language": "en",
                "text_snippet": "This is the first bulk import test document.",
                "tags": ["bulk", "test", "import"],
                "legal_domain": "Administrative Law",
                "document_type": "Act",
                "status": "active"
            },
            {
                "source_title": "Bulk Import Test Document 2",
                "act_or_rule": "Bulk Test Act 2024",
                "article_or_section": "Section 2",
                "language": "en",
                "text_snippet": "This is the second bulk import test document.",
                "tags": ["bulk", "test", "import"],
                "legal_domain": "Civil Law",
                "document_type": "Rule",
                "status": "active"
            }
        ]
        
        # Create JSON file content
        json_content = json.dumps(sample_documents, indent=2)
        json_file = io.BytesIO(json_content.encode('utf-8'))
        
        files = {'file': ('test_documents.json', json_file, 'application/json')}
        
        success, response = self.run_test(
            "Bulk Import JSON", 
            "POST", 
            "legal-documents/bulk-import", 
            200, 
            files=files
        )
        
        if success and isinstance(response, dict):
            total = response.get('total_documents', 0)
            imported = response.get('imported_successfully', 0)
            errors = response.get('errors', [])
            print(f"   Total documents: {total}")
            print(f"   Successfully imported: {imported}")
            print(f"   Errors: {len(errors)}")
            if errors:
                print(f"   First error: {errors[0]}")
        
        return success, response

    def test_document_template(self):
        """Test getting document template"""
        success, response = self.run_test("Get Document Template", "GET", "legal-documents/template", 200)
        if success and isinstance(response, dict):
            template = response.get('template', {})
            domains = response.get('available_domains', [])
            doc_types = response.get('available_document_types', [])
            print(f"   Template fields: {len(template)}")
            print(f"   Available domains: {len(domains)}")
            print(f"   Available document types: {len(doc_types)}")
        return success, response

    def test_query_with_filters(self):
        """Test query with domain and document type filters"""
        query_data = {
            "query": "What are the constitutional rights in Nepal?",
            "language_preference": "en",
            "domain_filter": "Constitutional Law",
            "document_type_filter": "Constitution"
        }
        
        success, response = self.run_test(
            "Query with Filters", 
            "POST", 
            "query", 
            200, 
            data=query_data,
            timeout=45
        )
        
        if success and isinstance(response, dict):
            answer = response.get('answer', '')
            quotes = response.get('quotes', [])
            citations = response.get('citations', [])
            print(f"   Answer length: {len(answer)}")
            print(f"   Quotes: {len(quotes)}")
            print(f"   Citations: {len(citations)}")
            
            # Check if citations are from constitutional law
            constitutional_citations = [c for c in citations if 'Constitution' in c.get('act_or_rule', '')]
            print(f"   Constitutional citations: {len(constitutional_citations)}")
        
        return success, response

    def test_delete_legal_document(self):
        """Test deleting a legal document"""
        if not self.created_document_id:
            print("   ⚠️  Skipping delete test - no document ID available")
            return False, {}
        
        success, response = self.run_test(
            "Delete Legal Document", 
            "DELETE", 
            f"legal-documents/{self.created_document_id}", 
            200
        )
        
        if success:
            print(f"   Successfully deleted document {self.created_document_id}")
        
        return success, response

    def test_sample_queries(self):
        """Test the sample queries mentioned in the requirements"""
        sample_queries = [
            "What documents are required to open a bank account?",
            "How to register a marriage in Nepal?", 
            "What are the requirements for driving license?",
            "How to transfer property in Nepal?",
            "What is the process for foreign employment?"
        ]
        
        results = []
        for i, query in enumerate(sample_queries, 1):
            query_data = {
                "query": query,
                "language_preference": "en"
            }
            
            success, response = self.run_test(
                f"Sample Query {i}: {query[:30]}...", 
                "POST", 
                "query", 
                200, 
                data=query_data,
                timeout=45
            )
            
            if success and isinstance(response, dict):
                answer_length = len(response.get('answer', ''))
                quotes_count = len(response.get('quotes', []))
                citations_count = len(response.get('citations', []))
                print(f"   Answer: {answer_length} chars, Quotes: {quotes_count}, Citations: {citations_count}")
            
            results.append(success)
        
        passed_queries = sum(results)
        print(f"\n   📊 Sample Queries Summary: {passed_queries}/{len(sample_queries)} passed")
        return all(results), results

def main():
    print("🚀 Starting Enhanced NyayaSathi Document Management API Tests")
    print("=" * 80)
    
    tester = EnhancedNyayaSathiAPITester()
    
    # Test sequence for enhanced features
    tests = [
        ("Get Legal Domains", tester.test_get_domains),
        ("Get Document Types", tester.test_get_document_types),
        ("Get Statistics", tester.test_get_statistics),
        ("Get Legal Documents", tester.test_get_legal_documents),
        ("Get Legal Documents with Filters", tester.test_get_legal_documents_with_filters),
        ("Document Template", tester.test_document_template),
        ("Create Legal Document", tester.test_create_legal_document),
        ("Update Legal Document", tester.test_update_legal_document),
        ("Advanced Search", tester.test_advanced_search),
        ("Bulk Import JSON", tester.test_bulk_import_json),
        ("Query with Filters", tester.test_query_with_filters),
        ("Sample Queries", tester.test_sample_queries),
        ("Delete Legal Document", tester.test_delete_legal_document),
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
    print("\n" + "=" * 80)
    print("📊 ENHANCED FEATURES TEST SUMMARY")
    print("=" * 80)
    print(f"Tests run: {tester.tests_run}")
    print(f"Tests passed: {tester.tests_passed}")
    print(f"Success rate: {(tester.tests_passed/tester.tests_run*100):.1f}%")
    
    print("\n📋 DETAILED RESULTS:")
    for test_name, result in results.items():
        status = "✅ PASS" if result["success"] else "❌ FAIL"
        print(f"  {status} - {test_name}")
        if not result["success"] and "error" in result:
            print(f"    Error: {result['error']}")
    
    # Check critical enhanced functionality
    critical_tests = [
        "Get Legal Domains", "Get Document Types", "Get Statistics", 
        "Get Legal Documents", "Create Legal Document", "Advanced Search"
    ]
    critical_failures = [test for test in critical_tests if not results.get(test, {}).get("success", False)]
    
    if critical_failures:
        print(f"\n⚠️  CRITICAL ENHANCED FEATURE FAILURES: {critical_failures}")
        return 1
    else:
        print(f"\n✅ All critical enhanced features working!")
        return 0

if __name__ == "__main__":
    sys.exit(main())