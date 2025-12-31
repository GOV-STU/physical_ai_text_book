#!/usr/bin/env python3
"""
Test script to verify the local agent implementation works without API keys
"""

import os
import sys
from unittest.mock import patch, MagicMock

def test_local_agent():
    """Test that the agent works with mocked retrieval functionality."""

    # Mock the retrieval validator to avoid needing actual Qdrant connection
    with patch('agent.RetrievalValidator') as mock_retrieval:
        mock_validator_instance = MagicMock()

        # Mock the retrieve_and_validate method to return sample results
        mock_result = MagicMock()
        mock_result.total_chunks_found = 2
        mock_result.retrieved_chunks = [
            MagicMock(content="This is sample content about AI.", source_url="http://example.com/doc1",
                     similarity_score=0.85, document_title="AI Principles", chunk_index=0,
                     total_chunks=1, metadata={}, word_count=100),
            MagicMock(content="Another sample about machine learning.", source_url="http://example.com/doc2",
                     similarity_score=0.75, document_title="ML Concepts", chunk_index=0,
                     total_chunks=1, metadata={}, word_count=80)
        ]
        mock_result.retrieved_chunks[0].content = "This is sample content about AI."
        mock_result.retrieved_chunks[0].source_url = "http://example.com/doc1"
        mock_result.retrieved_chunks[0].similarity_score = 0.85
        mock_result.retrieved_chunks[0].document_title = "AI Principles"

        mock_result.retrieved_chunks[1].content = "Another sample about machine learning."
        mock_result.retrieved_chunks[1].source_url = "http://example.com/doc2"
        mock_result.retrieved_chunks[1].similarity_score = 0.75
        mock_result.retrieved_chunks[1].document_title = "ML Concepts"

        mock_validator_instance.retrieve_and_validate.return_value = mock_result
        mock_retrieval.return_value = mock_validator_instance

        try:
            # Import and test the agent
            from agent import BookContentAgent
            agent = BookContentAgent()
            print("✓ BookContentAgent instantiated successfully with mocked retrieval")

            # Test that the agent has the expected methods
            assert hasattr(agent, 'chat_simple'), "chat_simple method should exist"
            assert hasattr(agent, 'create_thread'), "create_thread method should exist"
            # Note: retrieve_book_content is a local function inside __init__, so we test indirectly
            print("✓ BookContentAgent has expected methods")

            # Test the chat_simple method with mocked retrieval
            response = agent.chat_simple("What is AI?")

            print(f"✓ chat_simple method works, response length: {len(response)} characters")
            print(f"Sample response: {response[:100]}...")

            # Test the internal retrieve_book_content method indirectly
            retrieval_result = agent.retrieve_book_content("What is AI?")
            assert retrieval_result['status'] == 'success', "Retrieval should succeed with mocked data"
            assert len(retrieval_result['chunks']) == 2, "Should have 2 chunks from mock"
            print("✓ retrieve_book_content method works correctly")

        except Exception as e:
            print(f"✗ Error with agent: {e}")
            import traceback
            traceback.print_exc()
            return False

    return True

def test_api_integration():
    """Test that the API works with the local agent."""

    # Mock the retrieval validator in the API context
    with patch('api.RetrievalValidator') as mock_retrieval:
        mock_validator_instance = MagicMock()

        # Mock the retrieve_and_validate method to return sample results
        mock_result = MagicMock()
        mock_result.total_chunks_found = 1
        mock_result.retrieved_chunks = [
            MagicMock(content="Sample book content about RAG systems.", source_url="http://example.com/book",
                     similarity_score=0.9, document_title="RAG Implementation Guide", chunk_index=0,
                     total_chunks=1, metadata={}, word_count=120)
        ]
        mock_result.retrieved_chunks[0].content = "Sample book content about RAG systems."
        mock_result.retrieved_chunks[0].source_url = "http://example.com/book"
        mock_result.retrieved_chunks[0].similarity_score = 0.9
        mock_result.retrieved_chunks[0].document_title = "RAG Implementation Guide"

        mock_validator_instance.retrieve_and_validate.return_value = mock_result
        mock_retrieval.return_value = mock_validator_instance

        try:
            # Import and test the API
            import api
            print("✓ API module loaded successfully with mocked retrieval")

            # Check that the app object exists
            assert hasattr(api, 'app'), "API should have app object"
            print("✓ API has FastAPI app object")

            # Check that expected endpoints exist
            routes = [route.path for route in api.app.routes]
            assert "/api/query" in routes, "/api/query endpoint should exist"
            assert "/" in routes, "Root endpoint should exist"
            assert "/health" in routes, "/health endpoint should exist"
            print("✓ API has expected endpoints")

        except Exception as e:
            print(f"✗ Error with API: {e}")
            import traceback
            traceback.print_exc()
            return False

    return True

if __name__ == "__main__":
    print("Testing local agent implementation without API keys...\n")

    print("1. Testing local agent functionality:")
    agent_success = test_local_agent()

    print("\n2. Testing API integration:")
    api_success = test_api_integration()

    if agent_success and api_success:
        print("\n✓ All tests passed! The implementation works without requiring API keys.")
        print("\nSummary:")
        print("- Local agent successfully mocks retrieval functionality")
        print("- Agent can process queries using simulated responses")
        print("- API properly integrates with the local agent")
        print("- No external API calls required for basic functionality")
        sys.exit(0)
    else:
        print("\n✗ Some tests failed.")
        sys.exit(1)