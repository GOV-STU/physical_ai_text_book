"""
Module for testing embedding quality and verification.
"""
from typing import List, Dict, Any
import logging
from .embedder import Embedder
from .storage import Storage
from .config import ConfigManager


class TestInterface:
    """
    Provides interface for testing embedding quality and verification.
    """

    def __init__(self, config_manager: ConfigManager):
        """
        Initialize the test interface with configuration.

        Args:
            config_manager: Configuration manager instance
        """
        self.config = config_manager
        self.logger = logging.getLogger(__name__)

        # Initialize embedder and storage based on configuration
        cohere_config = self.config.get_cohere_config()
        qdrant_config = self.config.get_qdrant_config()

        self.embedder = Embedder(
            api_key=cohere_config.get('api_key'),
            model=cohere_config.get('model', 'embed-multilingual-v2.0')
        )
        self.storage = Storage(
            url=qdrant_config.get('url'),
            api_key=qdrant_config.get('api_key'),
            collection_name=qdrant_config.get('collection_name', 'document_embeddings')
        )

    def test_query(self, query: str, top_k: int = 5, filters: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Perform a test query against the stored embeddings.

        Args:
            query: Query string to search for
            top_k: Number of results to return
            filters: Optional filters to apply to the search

        Returns:
            List of search results with content and similarity scores
        """
        try:
            # Generate embedding for the query
            query_embedding = self.embedder.embed_single_text(query)

            if not query_embedding:
                self.logger.error("Failed to generate embedding for query")
                return []

            # Search for similar embeddings in storage
            results = self.storage.search_similar(
                query_embedding=query_embedding,
                top_k=top_k,
                filters=filters
            )

            self.logger.info(f"Test query '{query}' returned {len(results)} results")
            return results

        except Exception as e:
            self.logger.error(f"Error in test query '{query}': {str(e)}")
            return []

    def verify_embedding_quality(self, test_queries: List[str], expected_results: List[List[str]] = None) -> Dict[str, Any]:
        """
        Verify embedding quality by running test queries and optionally comparing with expected results.

        Args:
            test_queries: List of test queries to run
            expected_results: Optional list of expected result IDs for each query

        Returns:
            Dictionary with quality metrics and test results
        """
        results = {
            'total_queries': len(test_queries),
            'successful_queries': 0,
            'failed_queries': 0,
            'query_results': [],
            'quality_metrics': {}
        }

        for i, query in enumerate(test_queries):
            try:
                query_results = self.test_query(query)
                results['successful_queries'] += 1

                query_result = {
                    'query': query,
                    'results': query_results,
                    'result_count': len(query_results)
                }

                # If expected results are provided, calculate relevance metrics
                if expected_results and i < len(expected_results):
                    expected_ids = set(expected_results[i])
                    actual_ids = {result['id'] for result in query_results}
                    relevant_found = expected_ids.intersection(actual_ids)

                    query_result['expected_result_count'] = len(expected_ids)
                    query_result['relevant_found'] = len(relevant_found)
                    query_result['recall'] = len(relevant_found) / len(expected_ids) if expected_ids else 0

                results['query_results'].append(query_result)

            except Exception as e:
                results['failed_queries'] += 1
                self.logger.error(f"Error testing query '{query}': {str(e)}")

        # Calculate overall quality metrics
        if results['total_queries'] > 0:
            results['quality_metrics']['success_rate'] = results['successful_queries'] / results['total_queries']

        return results

    def run_basic_quality_tests(self) -> Dict[str, Any]:
        """
        Run basic quality tests with sample queries.

        Returns:
            Dictionary with test results
        """
        # Sample test queries that should find relevant content if embeddings are good
        test_queries = [
            "How to set up the development environment?",
            "What are the configuration options?",
            "Installation guide",
            "Getting started tutorial",
            "API documentation"
        ]

        return self.verify_embedding_quality(test_queries)

    def search_by_source_url(self, query: str, source_url: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for content within a specific source URL.

        Args:
            query: Query string to search for
            source_url: URL to limit search to
            top_k: Number of results to return

        Returns:
            List of search results from the specified URL
        """
        filters = {"source_url": source_url}
        return self.test_query(query, top_k=top_k, filters=filters)

    def search_by_document_title(self, query: str, document_title: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for content within a specific document by title.

        Args:
            query: Query string to search for
            document_title: Title of document to limit search to
            top_k: Number of results to return

        Returns:
            List of search results from the specified document
        """
        filters = {"document_title": document_title}
        return self.test_query(query, top_k=top_k, filters=filters)

    def get_collection_statistics(self) -> Dict[str, Any]:
        """
        Get statistics about the stored embeddings collection.

        Returns:
            Dictionary with collection statistics
        """
        try:
            info = self.storage.get_collection_info()
            return {
                'collection_name': info.get('name', 'Unknown'),
                'vector_size': info.get('vector_size', 0),
                'distance_metric': info.get('distance', 'Unknown'),
                'total_embeddings': info.get('point_count', 0)
            }
        except Exception as e:
            self.logger.error(f"Error getting collection statistics: {str(e)}")
            return {}