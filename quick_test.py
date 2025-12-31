#!/usr/bin/env python3
"""
Quick test to verify the validation is working
"""

from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Mock the retrieval before importing to avoid API key issues
with patch('agent.RetrievalValidator') as mock_retrieval:
    mock_validator_instance = MagicMock()
    mock_result = MagicMock()
    mock_result.total_chunks_found = 1
    mock_result.retrieved_chunks = [
        MagicMock(content="Sample content", source_url="http://example.com",
                 similarity_score=0.9, document_title="Test Doc", chunk_index=0,
                 total_chunks=1, metadata={}, word_count=120)
    ]
    mock_result.retrieved_chunks[0].content = "Sample content"
    mock_result.retrieved_chunks[0].source_url = "http://example.com"
    mock_result.retrieved_chunks[0].similarity_score = 0.9
    mock_result.retrieved_chunks[0].document_title = "Test Doc"

    mock_validator_instance.retrieve_and_validate.return_value = mock_result
    mock_retrieval.return_value = mock_validator_instance

    # Now import the app
    from api import app
    client = TestClient(app)

    print("Testing 'string' query:")
    response = client.post('/api/query', json={'query': 'string'})
    print(f'Response status: {response.status_code}')
    if response.status_code == 400:
        print('SUCCESS: "string" query was correctly rejected')
        print(f'Response: {response.json()}')
    else:
        print(f'ISSUE: "string" query was not rejected, got status {response.status_code}')
        print(f'Response: {response.json() if response.content else "No content"}')

    print("\nTesting 'test' query:")
    response = client.post('/api/query', json={'query': 'test'})
    print(f'Response status: {response.status_code}')
    if response.status_code == 400:
        print('SUCCESS: "test" query was correctly rejected')
    else:
        print(f'ISSUE: "test" query was not rejected, got status {response.status_code}')

    print("\nTesting valid query:")
    response = client.post('/api/query', json={'query': 'What is AI?'})
    print(f'Response status: {response.status_code}')
    if response.status_code == 200:
        print('SUCCESS: Valid query was accepted')
    else:
        print(f'ISSUE: Valid query was rejected, got status {response.status_code}')

    print("\nTesting repeated character queries:")
    for query in ['aaa', 'bbbb', 'ccccc']:
        response = client.post('/api/query', json={'query': query})
        status = "PASS" if response.status_code == 400 else "FAIL"
        print(f'  Query "{query}": Status {response.status_code} ({status})')