#!/usr/bin/env python3
"""
Comprehensive test to verify the API validation for placeholder queries
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient

def test_api_validation():
    """Test that the API properly rejects placeholder queries."""

    # Mock the retrieval validator in agent.py to avoid needing actual Qdrant connection
    with patch('agent.RetrievalValidator') as mock_retrieval:
        mock_validator_instance = MagicMock()

        # Mock the retrieve_and_validate method to return sample results
        mock_result = MagicMock()
        mock_result.total_chunks_found = 1
        mock_result.retrieved_chunks = [
            MagicMock(content="Sample book content about RAG systems.",
                     source_url="http://example.com/book",
                     similarity_score=0.9,
                     document_title="RAG Implementation Guide",
                     chunk_index=0,
                     total_chunks=1,
                     metadata={},
                     word_count=120)
        ]
        mock_result.retrieved_chunks[0].content = "Sample book content about RAG systems."
        mock_result.retrieved_chunks[0].source_url = "http://example.com/book"
        mock_result.retrieved_chunks[0].similarity_score = 0.9
        mock_result.retrieved_chunks[0].document_title = "RAG Implementation Guide"

        mock_validator_instance.retrieve_and_validate.return_value = mock_result
        mock_retrieval.return_value = mock_validator_instance

        # Now import the app after patching
        from api import app
        client = TestClient(app)

        # Test cases for placeholder queries that should be rejected
        placeholder_queries = [
            'string',
            'test',
            'hello',
            'query',
            'text',
            'data',
            'input',
            'example',
            'sample',
            'dummy',
            'placeholder',
            'aaa',      # Repeated characters
            'bbbb',     # Repeated characters
            'cccccc',   # More repeated characters
        ]

        print("Testing placeholder queries that should be rejected:")
        all_passed = True
        for query in placeholder_queries:
            response = client.post("/api/query", json={"query": query})
            if response.status_code == 400:
                print(f"  [PASS] '{query}' correctly rejected (status 400)")
            else:
                print(f"  [FAIL] '{query}' should have been rejected but got status {response.status_code}")
                all_passed = False

        # Test cases for valid queries that should be accepted
        valid_queries = [
            'What is artificial intelligence?',
            'Explain machine learning concepts',
            'How does RAG work?',
            'Tell me about neural networks',
            'What are the applications of AI?',
        ]

        print("\nTesting valid queries that should be accepted:")
        for query in valid_queries:
            response = client.post("/api/query", json={"query": query})
            if response.status_code == 200:
                print(f"  [PASS] '{query}' correctly accepted (status 200)")
            else:
                print(f"  [FAIL] '{query}' should have been accepted but got status {response.status_code}")
                all_passed = False

        # Test empty query (should be rejected by Pydantic validator)
        print("\nTesting empty query (should be rejected by Pydantic validator):")
        response = client.post("/api/query", json={"query": ""})
        if response.status_code in [400, 422]:  # Either 400 from our validation or 422 from Pydantic
            print(f"  [PASS] Empty query correctly rejected (status {response.status_code})")
        else:
            print(f"  [FAIL] Empty query should have been rejected but got status {response.status_code}")
            all_passed = False

        # Test very short query (should be accepted since it's not in the placeholder list)
        print("\nTesting very short query (should be accepted if not in placeholder list):")
        response = client.post("/api/query", json={"query": "hi"})
        if response.status_code == 200:
            print("  [PASS] Short query correctly accepted (status 200)")
        else:
            print(f"  [FAIL] Short query should have been accepted but got status {response.status_code}")
            all_passed = False

        print(f"\nOverall test result: {'PASSED' if all_passed else 'FAILED'}")
        return all_passed

if __name__ == "__main__":
    print("Testing API validation for placeholder queries...\n")
    success = test_api_validation()
    print("\nTesting completed!")
    sys.exit(0 if success else 1)