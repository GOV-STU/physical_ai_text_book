#!/usr/bin/env python3
"""
AI Agent with Retrieval-Augmented Generation Capabilities

This script creates an AI agent that can answer questions about book content
by retrieving relevant information from a Qdrant vector database and using
local processing to generate responses based only on retrieved content.
"""

import os
import json
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables to check if we have the required keys
load_dotenv()

# Check if we have the required environment variables
required_vars = ['QDRANT_URL', 'QDRANT_API_KEY', 'COHERE_API_KEY']
env_values = [os.getenv(var) for var in required_vars]

# Check if all required environment variables exist and are not placeholder values
all_valid = True
for var, val in zip(required_vars, env_values):
    if not val or val == f'your-{var.lower().replace("_", "-")}-key' or val == 'https://your-qdrant-url' or val.startswith('your-') or val.startswith('https://your-'):
        all_valid = False
        break

has_required_vars = all_valid

if has_required_vars:
    # Use real retrieval if all required environment variables are properly set
    try:
        from retrieve import RetrievalValidator, RetrievedChunk
    except ImportError:
        print("Error: retrieve.py not found. Please ensure retrieve.py is in the same directory.")
        exit(1)
else:
    # Use mock retrieval for demonstration purposes
    try:
        from mock_retrieve import MockRetrievalValidator as RetrievalValidator, RetrievedChunk
        print("Using mock retrieval system for demonstration (API keys not properly configured)")
    except ImportError:
        print("Error: mock_retrieve.py not found. Please ensure mock_retrieve.py is in the same directory.")
        exit(1)

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class BookContentAgent:
    """
    AI Agent that uses local processing and existing retrieval logic to answer questions
    about book content based only on retrieved document chunks from Qdrant database.
    """

    def __init__(self):
        # Initialize the retrieval validator using existing logic
        try:
            self.retrieval_validator = RetrievalValidator()
        except ValueError as e:
            logger.error(f"Failed to initialize retrieval validator: {e}")
            raise

        logger.info("Book Content Agent initialized with local processing capabilities")

    def retrieve_book_content(self, query: str, top_k: int = 5, score_threshold: float = 0.5) -> Dict[str, Any]:
        """
        Retrieve book content chunks based on the query using existing retrieval logic.

        Args:
            query: The user's question about book content
            top_k: Number of chunks to retrieve
            score_threshold: Minimum similarity threshold

        Returns:
            Dictionary with retrieval results formatted for the agent
        """
        # Validate input parameters
        if not query or not isinstance(query, str) or len(query.strip()) == 0:
            return {
                "status": "error",
                "message": "Query must be a non-empty string.",
                "chunks": [],
                "source_count": 0
            }

        if not isinstance(top_k, int) or top_k < 1 or top_k > 20:
            return {
                "status": "error",
                "message": "top_k must be an integer between 1 and 20.",
                "chunks": [],
                "source_count": 0
            }

        if not isinstance(score_threshold, (int, float)) or score_threshold < 0.0 or score_threshold > 1.0:
            return {
                "status": "error",
                "message": "score_threshold must be a number between 0.0 and 1.0.",
                "chunks": [],
                "source_count": 0
            }

        try:
            logger.info(f"Retrieving content for query: '{query[:50]}...'")

            # Use the existing retrieval logic
            result = self.retrieval_validator.retrieve_and_validate(
                query=query,
                top_k=top_k,
                score_threshold=score_threshold
            )

            # Format results for the agent
            if result.total_chunks_found == 0:
                return {
                    "status": "no_results",
                    "message": "No relevant content found in the knowledge base for this query.",
                    "chunks": [],
                    "source_count": 0
                }

            # Convert RetrievedChunk objects to the format expected by the agent
            formatted_chunks = []
            for chunk in result.retrieved_chunks:
                formatted_chunks.append({
                    "content": chunk.content,
                    "source_url": chunk.source_url,
                    "similarity_score": chunk.similarity_score,
                    "document_title": chunk.document_title
                })

            return {
                "status": "success",
                "chunks": formatted_chunks,
                "source_count": len(set(c['source_url'] for c in formatted_chunks)),
                "message": f"Retrieved {len(formatted_chunks)} relevant content chunks."
            }

        except Exception as e:
            logger.error(f"Error retrieving content: {str(e)}")
            return {
                "status": "error",
                "message": f"Error retrieving content: {str(e)}",
                "chunks": [],
                "source_count": 0
            }

    def generate_response_from_chunks(self, query: str, chunks: List[Dict[str, Any]]) -> str:
        """
        Generate a response based on the query and retrieved content chunks using local processing.

        Args:
            query: The user's question
            chunks: List of retrieved content chunks

        Returns:
            Generated response based on retrieved content
        """
        if not chunks:
            return f"I couldn't find any relevant information in the knowledge base to answer your question: '{query}'. The information may not be available in the document collection."

        # Combine the retrieved content to form a response
        combined_content = "\n\n".join([chunk['content'] for chunk in chunks])

        # Create a response based on the retrieved content
        response = f"Based on the retrieved information:\n\n{combined_content[:1000]}..."

        # Add source attribution
        if chunks:
            unique_sources = list(set([chunk['document_title'] for chunk in chunks if chunk['document_title']]))
            if unique_sources:
                sources_str = ", ".join(unique_sources[:5])  # Limit to first 5 sources
                if len(unique_sources) > 5:
                    sources_str += f" (and {len(unique_sources) - 5} more)"
                response += f"\n\nSources: {sources_str}"

        return response

    def chat_simple(self, user_query: str) -> str:
        """
        Simple chat method that doesn't maintain conversation context.

        Args:
            user_query: The user's question

        Returns:
            Generated response based on retrieved content
        """
        try:
            # Retrieve relevant content
            retrieval_result = self.retrieve_book_content(user_query)

            if retrieval_result['status'] == 'error':
                return f"Error retrieving information: {retrieval_result['message']}"
            elif retrieval_result['status'] == 'no_results':
                return f"I couldn't find relevant information in the knowledge base to answer: '{user_query}'. The information may not be available in the document collection."
            else:
                # Generate response based on retrieved content
                response = self.generate_response_from_chunks(user_query, retrieval_result['chunks'])
                return response

        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            return "I encountered an error processing your request. Please try again."

    def create_thread(self) -> str:
        """Create a mock thread ID for maintaining conversation context."""
        import time
        return f"thread_{int(time.time())}_{id(self)}"


def main():
    """Main entry point for the Book Content Agent."""
    try:
        # Initialize the agent
        agent = BookContentAgent()

        print("Book Content AI Agent is ready!")
        print("Ask questions about book content, or type 'quit' to exit.\n")

        while True:
            user_input = input("Your question: ").strip()

            if user_input.lower() in ['quit', 'exit', 'q']:
                print("Goodbye!")
                break

            if not user_input:
                continue

            try:
                response = agent.chat_simple(user_input)
                print(f"\nAgent: {response}\n")
            except Exception as e:
                print(f"\nError: {str(e)}\n")

    except Exception as e:
        logger.error(f"Failed to initialize the agent: {e}")
        print(f"Error initializing the agent: {e}")


if __name__ == "__main__":
    main()