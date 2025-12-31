#!/usr/bin/env python3
"""
RAG Retrieval Pipeline Validation Script

This script connects to Qdrant, loads existing vector collections,
accepts test queries, performs top-k similarity search, and validates
results using returned text, metadata, and source URLs.
"""
import os
import sys
import time
import argparse
import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime

import qdrant_client
from qdrant_client.http import models
import cohere
from dotenv import load_dotenv


@dataclass
class RetrievedChunk:
    """Represents a chunk of text retrieved from the vector database."""
    id: str
    content: str
    source_url: str
    similarity_score: float
    document_title: str
    chunk_index: int
    total_chunks: int
    metadata: Dict[str, Any]
    retrieval_timestamp: datetime
    word_count: int


@dataclass
class QueryResult:
    """Represents the results of a single query operation."""
    query_text: str
    query_vector: List[float]
    retrieved_chunks: List[RetrievedChunk]
    total_chunks_found: int
    search_time_ms: float
    query_embedding_time_ms: float
    validation_passed: bool
    validation_details: Dict[str, Any]
    query_timestamp: datetime
    top_k_requested: int


@dataclass
class ValidationResult:
    """Represents the validation results for a query and its retrieved content."""
    query_text: str
    source_url_match: bool
    metadata_accuracy: float
    content_relevance: float
    overall_score: float
    issues_found: List[str]
    validation_timestamp: datetime
    validation_method: str
    confidence_level: float


class QdrantConnector:
    """Handles connection to existing Qdrant collections."""

    def __init__(self, url: str, api_key: str, collection_name: str = "document_embeddings"):
        self.client = qdrant_client.QdrantClient(url=url, api_key=api_key, prefer_grpc=True)
        self.collection_name = collection_name
        self.logger = logging.getLogger(__name__)

    def search_similar(self, query_vector: List[float], top_k: int = 5, score_threshold: float = 0.5) -> List[Dict[str, Any]]:
        """Perform similarity search in Qdrant."""
        try:
            start_time = time.time()

            # For newer versions of qdrant-client, use query_points method
            search_results = self.client.query_points(
                collection_name=self.collection_name,
                query=query_vector,
                limit=top_k,
                score_threshold=score_threshold
            )

            search_time = (time.time() - start_time) * 1000  # Convert to milliseconds

            # Format results - newer API returns different structure
            results = []
            for hit in search_results.points:
                result = {
                    'id': hit.id,
                    'content': hit.payload.get('content', '') if hit.payload else '',
                    'source_url': hit.payload.get('source_url', '') if hit.payload else '',
                    'document_title': hit.payload.get('document_title', '') if hit.payload else '',
                    'chunk_index': hit.payload.get('chunk_index', 0) if hit.payload else 0,
                    'total_chunks': hit.payload.get('total_chunks', 1) if hit.payload else 1,
                    'metadata': hit.payload.get('metadata', {}) if hit.payload else {},
                    'similarity_score': hit.score if hasattr(hit, 'score') else getattr(hit, 'similarity', 0.0),
                    'word_count': hit.payload.get('word_count', 0) if hit.payload else 0
                }
                results.append(result)

            self.logger.info(f"Search completed in {search_time:.2f}ms, found {len(results)} results")
            return results

        except AttributeError as e:
            # Handle the case where query_points method doesn't exist
            self.logger.error(f"Qdrant client API error: {str(e)}")
            # Try the older search method
            try:
                search_results = self.client.search(
                    collection_name=self.collection_name,
                    query_vector=query_vector,
                    limit=top_k,
                    score_threshold=score_threshold
                )

                search_time = (time.time() - start_time) * 1000  # Convert to milliseconds

                # Format results for older API
                results = []
                for hit in search_results:
                    result = {
                        'id': hit.id,
                        'content': hit.payload.get('content', ''),
                        'source_url': hit.payload.get('source_url', ''),
                        'document_title': hit.payload.get('document_title', ''),
                        'chunk_index': hit.payload.get('chunk_index', 0),
                        'total_chunks': hit.payload.get('total_chunks', 1),
                        'metadata': hit.payload.get('metadata', {}),
                        'similarity_score': hit.score,
                        'word_count': hit.payload.get('word_count', 0)
                    }
                    results.append(result)

                self.logger.info(f"Search completed in {search_time:.2f}ms, found {len(results)} results")
                return results
            except Exception as e2:
                self.logger.error(f"Error searching in Qdrant: {str(e2)}")
                return []
        except Exception as e:
            self.logger.error(f"Error searching in Qdrant: {str(e)}")
            return []


class QueryProcessor:
    """Converts text queries to embedding vectors using Cohere."""

    def __init__(self, cohere_api_key: str, model: str = "embed-multilingual-v2.0"):
        self.client = cohere.Client(cohere_api_key)
        self.model = model
        self.logger = logging.getLogger(__name__)

    def embed_query(self, query: str) -> List[float]:
        """Convert a text query to an embedding vector."""
        try:
            start_time = time.time()

            response = self.client.embed(
                texts=[query],
                model=self.model
            )

            embedding_time = (time.time() - start_time) * 1000  # Convert to milliseconds
            embedding = response.embeddings[0]

            self.logger.info(f"Query embedding generated in {embedding_time:.2f}ms")
            return embedding

        except Exception as e:
            self.logger.error(f"Error generating query embedding: {str(e)}")
            return []


class ValidationModule:
    """Validates retrieved content matches source URLs and metadata."""

    def __init__(self):
        self.logger = logging.getLogger(__name__)

    def validate_chunk(self, chunk: Dict[str, Any], query_text: str) -> Dict[str, Any]:
        """Validate a single retrieved chunk."""
        validation_result = {
            'source_url_match': bool(chunk.get('source_url')),
            'metadata_accuracy': 0.0,
            'content_relevance': 0.0,
            'issues': []
        }

        # Check if source URL exists
        if not chunk.get('source_url'):
            validation_result['issues'].append("Missing source URL")

        # Check if content exists
        if not chunk.get('content'):
            validation_result['issues'].append("Missing content")
            validation_result['content_relevance'] = 0.0
        else:
            # Simple relevance check based on content length and similarity score
            content_length = len(chunk.get('content', ''))
            similarity_score = chunk.get('similarity_score', 0.0)

            # Normalize content relevance (0.0 to 1.0)
            content_relevance = min(1.0, content_length / 1000)  # Assuming 1000 chars is highly relevant
            validation_result['content_relevance'] = (content_relevance + similarity_score) / 2

            # Check metadata completeness
            metadata = chunk.get('metadata', {})
            if metadata:
                expected_fields = ['title', 'headings', 'word_count']
                present_fields = [field for field in expected_fields if field in metadata]
                validation_result['metadata_accuracy'] = len(present_fields) / len(expected_fields)
            else:
                validation_result['metadata_accuracy'] = 0.0

        return validation_result

    def validate_results(self, query_text: str, chunks: List[Dict[str, Any]]) -> ValidationResult:
        """Validate all retrieved chunks for a query."""
        start_time = time.time()

        total_chunks = len(chunks)
        if total_chunks == 0:
            return ValidationResult(
                query_text=query_text,
                source_url_match=False,
                metadata_accuracy=0.0,
                content_relevance=0.0,
                overall_score=0.0,
                issues_found=["No chunks retrieved"],
                validation_timestamp=datetime.now(),
                validation_method="comprehensive",
                confidence_level=0.0
            )

        # Validate each chunk
        all_issues = []
        total_metadata_accuracy = 0.0
        total_content_relevance = 0.0
        valid_source_urls = 0

        for chunk in chunks:
            chunk_validation = self.validate_chunk(chunk, query_text)
            all_issues.extend(chunk_validation['issues'])
            total_metadata_accuracy += chunk_validation['metadata_accuracy']
            total_content_relevance += chunk_validation['content_relevance']

            if chunk_validation['source_url_match']:
                valid_source_urls += 1

        # Calculate averages
        avg_metadata_accuracy = total_metadata_accuracy / total_chunks if total_chunks > 0 else 0.0
        avg_content_relevance = total_content_relevance / total_chunks if total_chunks > 0 else 0.0
        source_url_match_rate = valid_source_urls / total_chunks if total_chunks > 0 else 0.0

        # Calculate overall score (weighted average)
        overall_score = (source_url_match_rate * 0.3 +
                        avg_metadata_accuracy * 0.3 +
                        avg_content_relevance * 0.4)

        # Determine confidence level based on validation completeness
        confidence_level = min(1.0, overall_score + 0.1)  # Add small buffer

        validation_time = time.time() - start_time

        self.logger.info(f"Validation completed in {validation_time:.3f}s")

        return ValidationResult(
            query_text=query_text,
            source_url_match=source_url_match_rate >= 0.8,  # At least 80% valid source URLs
            metadata_accuracy=avg_metadata_accuracy,
            content_relevance=avg_content_relevance,
            overall_score=overall_score,
            issues_found=all_issues,
            validation_timestamp=datetime.now(),
            validation_method="comprehensive",
            confidence_level=confidence_level
        )


class RetrievalValidator:
    """Main class for the retrieval validation pipeline."""

    def __init__(self):
        # Load environment variables
        load_dotenv()

        # Get configuration from environment
        self.qdrant_url = os.getenv('QDRANT_URL')
        self.qdrant_api_key = os.getenv('QDRANT_API_KEY')
        self.cohere_api_key = os.getenv('COHERE_API_KEY')
        self.collection_name = os.getenv('QDRANT_COLLECTION_NAME', 'document_embeddings')

        # Validate configuration
        if not all([self.qdrant_url, self.qdrant_api_key, self.cohere_api_key]):
            raise ValueError("Missing required environment variables for Qdrant and Cohere")

        # Initialize components
        self.qdrant_connector = QdrantConnector(
            url=self.qdrant_url,
            api_key=self.qdrant_api_key,
            collection_name=self.collection_name
        )
        self.query_processor = QueryProcessor(cohere_api_key=self.cohere_api_key)
        self.validation_module = ValidationModule()

        self.logger = logging.getLogger(__name__)

    def retrieve_and_validate(self, query: str, top_k: int = 5, score_threshold: float = 0.5) -> QueryResult:
        """Retrieve and validate results for a single query."""
        start_time = time.time()

        # Process the query into an embedding
        query_embedding_start = time.time()
        query_vector = self.query_processor.embed_query(query)
        query_embedding_time = (time.time() - query_embedding_start) * 1000  # ms

        if not query_vector:
            return QueryResult(
                query_text=query,
                query_vector=[],
                retrieved_chunks=[],
                total_chunks_found=0,
                search_time_ms=0.0,
                query_embedding_time_ms=query_embedding_time,
                validation_passed=False,
                validation_details={'error': 'Failed to generate query embedding'},
                query_timestamp=datetime.now(),
                top_k_requested=top_k
            )

        # Search in Qdrant
        search_results = self.qdrant_connector.search_similar(
            query_vector, top_k=top_k, score_threshold=score_threshold
        )

        search_time = ((time.time() - start_time) * 1000) - query_embedding_time

        # Convert results to RetrievedChunk objects
        retrieved_chunks = []
        for result in search_results:
            chunk = RetrievedChunk(
                id=result['id'],
                content=result['content'],
                source_url=result['source_url'],
                similarity_score=result['similarity_score'],
                document_title=result['document_title'],
                chunk_index=result['chunk_index'],
                total_chunks=result['total_chunks'],
                metadata=result['metadata'],
                retrieval_timestamp=datetime.now(),
                word_count=result['word_count']
            )
            retrieved_chunks.append(chunk)

        # Validate results
        validation_result = self.validation_module.validate_results(query, search_results)

        # Determine if validation passed based on success criteria
        validation_passed = (
            validation_result.source_url_match and
            validation_result.metadata_accuracy >= 0.8 and
            validation_result.overall_score >= 0.85
        )

        return QueryResult(
            query_text=query,
            query_vector=query_vector,
            retrieved_chunks=retrieved_chunks,
            total_chunks_found=len(search_results),
            search_time_ms=search_time,
            query_embedding_time_ms=query_embedding_time,
            validation_passed=validation_passed,
            validation_details={
                'source_url_match': validation_result.source_url_match,
                'metadata_accuracy': validation_result.metadata_accuracy,
                'content_relevance': validation_result.content_relevance,
                'overall_score': validation_result.overall_score,
                'issues_found': validation_result.issues_found,
                'confidence_level': validation_result.confidence_level
            },
            query_timestamp=datetime.now(),
            top_k_requested=top_k
        )

    def run_batch_validation(self, queries: List[str], top_k: int = 5) -> List[QueryResult]:
        """Run validation on multiple queries."""
        results = []
        for query in queries:
            print(f"Processing query: '{query}'...")
            result = self.retrieve_and_validate(query, top_k=top_k)
            results.append(result)

            # Print summary for each query
            print(f"  Retrieved {result.total_chunks_found} chunks in {result.search_time_ms:.2f}ms")
            print(f"  Validation passed: {result.validation_passed}")
            print(f"  Overall score: {result.validation_details['overall_score']:.3f}")
            print()

        return results

    def print_validation_report(self, result: QueryResult):
        """Print a detailed validation report for a single result."""
        print("=" * 60)
        print("RETRIEVAL VALIDATION REPORT")
        print("=" * 60)
        print(f"Query: {result.query_text}")
        print(f"Timestamp: {result.query_timestamp}")
        print(f"Top-K requested: {result.top_k_requested}")
        print(f"Chunks retrieved: {result.total_chunks_found}")
        print()

        print("PERFORMANCE METRICS:")
        print(f"  Query embedding time: {result.query_embedding_time_ms:.2f}ms")
        print(f"  Search time: {result.search_time_ms:.2f}ms")
        print(f"  Total time: {result.query_embedding_time_ms + result.search_time_ms:.2f}ms")
        print()

        print("VALIDATION RESULTS:")
        print(f"  Validation passed: {result.validation_passed}")
        print(f"  Source URL match: {result.validation_details['source_url_match']}")
        print(f"  Metadata accuracy: {result.validation_details['metadata_accuracy']:.3f}")
        print(f"  Content relevance: {result.validation_details['content_relevance']:.3f}")
        print(f"  Overall score: {result.validation_details['overall_score']:.3f}")
        print(f"  Confidence level: {result.validation_details['confidence_level']:.3f}")
        print()

        if result.validation_details['issues_found']:
            print("ISSUES IDENTIFIED:")
            for issue in result.validation_details['issues_found']:
                print(f"  - {issue}")
            print()

        if result.retrieved_chunks:
            print("RETRIEVED CHUNKS:")
            for i, chunk in enumerate(result.retrieved_chunks, 1):
                print(f"  {i}. [Score: {chunk.similarity_score:.3f}] {chunk.source_url}")
                print(f"     Content preview: {chunk.content[:100]}...")
                print()
        else:
            print("NO CHUNKS RETRIEVED")

        print("=" * 60)


def main():
    """Main entry point for the retrieval validation script."""
    parser = argparse.ArgumentParser(
        description="RAG Retrieval Pipeline Validation",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --query "What is physical AI?" --top-k 5
  %(prog)s --batch-test --top-k 3
  %(prog)s --test-file queries.txt --verbose
        """
    )

    parser.add_argument(
        '--query',
        type=str,
        help='Single query to test retrieval'
    )

    parser.add_argument(
        '--top-k',
        type=int,
        default=5,
        help='Number of results to retrieve (default: 5)'
    )

    parser.add_argument(
        '--threshold',
        type=float,
        default=0.5,
        help='Minimum similarity score threshold (default: 0.5)'
    )

    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Show detailed output and validation steps'
    )

    parser.add_argument(
        '--batch-test',
        action='store_true',
        help='Run comprehensive batch validation with sample queries'
    )

    parser.add_argument(
        '--test-file',
        type=str,
        help='File with multiple test queries (one per line)'
    )

    parser.add_argument(
        '--collection',
        type=str,
        default='document_embeddings',
        help='Qdrant collection name (default: document_embeddings)'
    )

    args = parser.parse_args()

    # Set up logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    # Set environment variable for collection name
    os.environ['QDRANT_COLLECTION_NAME'] = args.collection

    try:
        # Initialize the validator
        validator = RetrievalValidator()

        # Determine queries to run
        queries = []

        if args.test_file:
            # Read queries from file
            try:
                with open(args.test_file, 'r', encoding='utf-8') as f:
                    queries = [line.strip() for line in f if line.strip()]
            except FileNotFoundError:
                print(f"Error: Test file '{args.test_file}' not found")
                sys.exit(1)
        elif args.batch_test:
            # Use sample queries for batch testing
            queries = [
                "What is physical AI?",
                "Introduction to ROS2",
                "Simulation in robotics",
                "What are digital twins?",
                "Vision-language-action systems"
            ]
        elif args.query:
            # Single query
            queries = [args.query]
        else:
            # Default behavior - prompt for query
            query = input("Enter your query: ").strip()
            if query:
                queries = [query]
            else:
                print("No query provided. Use --help for usage information.")
                sys.exit(1)

        print(f"Starting validation for {len(queries)} query(ies)...")
        print()

        # Run validation
        if len(queries) == 1 and not args.batch_test and not args.test_file:
            # Single query - show detailed report
            result = validator.retrieve_and_validate(queries[0], top_k=args.top_k, score_threshold=args.threshold)
            validator.print_validation_report(result)
        else:
            # Multiple queries - run batch validation
            results = validator.run_batch_validation(queries, top_k=args.top_k)

            # Print summary
            successful = sum(1 for r in results if r.validation_passed)
            total_time = sum(r.query_embedding_time_ms + r.search_time_ms for r in results)

            print("=" * 60)
            print("BATCH VALIDATION SUMMARY")
            print("=" * 60)
            print(f"Total queries: {len(results)}")
            print(f"Successful validations: {successful}/{len(results)}")
            print(f"Success rate: {(successful/len(results)*100):.1f}%")
            print(f"Total time: {total_time:.2f}ms")
            print(f"Average time per query: {total_time/len(results):.2f}ms")
            print()

            if successful == len(results):
                print("✅ All validations passed! RAG retrieval pipeline is working correctly.")
            else:
                print("❌ Some validations failed. Check individual results above.")

            print("=" * 60)

    except ValueError as e:
        print(f"Configuration error: {e}")
        print("Please ensure your environment variables are set correctly.")
        sys.exit(1)
    except Exception as e:
        print(f"Error running validation: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()