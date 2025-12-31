#!/usr/bin/env python3
"""
End-to-end test for the Book Embeddings Pipeline.
This script demonstrates the full functionality of the pipeline.
"""
import os
import sys
import time
import logging
from typing import List

# Add src to path to import modules
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.config import ConfigManager
from src.pipeline import PipelineOrchestrator
from src.test_interface import TestInterface
from src.utils.logger import setup_root_logger


def run_end_to_end_test():
    """
    Run an end-to-end test of the Book Embeddings Pipeline.
    """
    print("Starting end-to-end test of Book Embeddings Pipeline...")
    print("=" * 60)

    # Set up logging
    setup_root_logger(level=logging.INFO)

    # Create configuration manager
    try:
        config_manager = ConfigManager()
        print("✓ Configuration manager initialized")
    except Exception as e:
        print(f"✗ Failed to initialize configuration manager: {e}")
        return False

    # Validate required configuration
    validation_results = config_manager.validate()
    missing_fields = [field for field, valid in validation_results.items() if not valid]

    if missing_fields:
        print(f"X Missing required configuration fields: {', '.join(missing_fields)}")
        print("Please set the required environment variables in your .env file.")
        return False

    print("[OK] Configuration validated successfully")

    # Create pipeline orchestrator
    try:
        pipeline = PipelineOrchestrator(config_manager)
        print("[OK] Pipeline orchestrator created")
    except Exception as e:
        print(f"[ERROR] Failed to create pipeline orchestrator: {e}")
        return False

    # Test with sample URLs (using public documentation sites)
    sample_urls = [
        "https://docs.python.org/3/",
        "https://requests.readthedocs.io/en/latest/",
        # Add more sample URLs as needed
    ]

    print(f"\nTesting with sample URLs: {sample_urls}")

    try:
        # Run the pipeline
        print("\n--- Running Pipeline ---")
        start_time = time.time()
        results = pipeline.run_pipeline(sample_urls[:1])  # Test with just one URL to avoid rate limits
        end_time = time.time()

        print(f"\n[OK] Pipeline completed in {end_time - start_time:.2f} seconds")
        print(f"[OK] Job ID: {results['job_id']}")
        print(f"[OK] Status: {results['status']}")
        print(f"[OK] URLs Processed: {results['urls_processed']}/{results['total_urls']}")
        print(f"[OK] Success Rate: {results['success_rate']:.2f}%")

        if results['error_log']:
            print(f"[WARN] Errors encountered: {len(results['error_log'])}")
            for error in results['error_log']:
                print(f"  - {error['url']}: {error['error']}")
        else:
            print("[OK] No errors encountered")

    except Exception as e:
        print(f"[ERROR] Pipeline execution failed: {e}")
        return False

    # Test the search functionality
    try:
        print("\n--- Testing Search Functionality ---")
        test_interface = TestInterface(config_manager)

        # Run basic quality tests
        quality_results = test_interface.run_basic_quality_tests()
        print(f"[OK] Quality test completed with {quality_results['successful_queries']}/{quality_results['total_queries']} successful queries")

        # Test specific search query
        search_results = test_interface.test_query("Python requests library", top_k=3)
        print(f"[OK] Search test completed, found {len(search_results)} results")

        # Show collection statistics
        stats = test_interface.get_collection_statistics()
        print(f"[OK] Collection statistics: {stats}")

    except Exception as e:
        print(f"[ERROR] Search functionality test failed: {e}")
        return False

    print("\n" + "=" * 60)
    print("[OK] End-to-end test completed successfully!")
    print("Pipeline is working correctly with the provided configuration.")
    print("You can now use the pipeline with your own URLs.")

    return True


def test_configuration():
    """
    Test that the required configuration is available.
    """
    print("Testing configuration...")

    # Check if environment variables are set
    required_vars = ['COHERE_API_KEY', 'QDRANT_URL', 'QDRANT_API_KEY']
    missing_vars = []

    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)

    if missing_vars:
        print(f"[ERROR] Missing environment variables: {', '.join(missing_vars)}")
        print("\nPlease set these environment variables or update your .env file:")
        print("  - COHERE_API_KEY: Your Cohere API key")
        print("  - QDRANT_URL: Your Qdrant cluster URL")
        print("  - QDRANT_API_KEY: Your Qdrant API key")
        return False

    print("[OK] All required environment variables are set")
    return True


def main():
    """
    Main entry point for the end-to-end test.
    """
    print("Book Embeddings Pipeline - End-to-End Test")
    print("This test verifies that all components of the pipeline are working correctly.")
    print()

    # Test configuration first
    if not test_configuration():
        print("\nConfiguration test failed. Please set up your environment variables.")
        return 1

    # Run end-to-end test
    success = run_end_to_end_test()

    if success:
        print("\n🎉 All tests passed! The pipeline is ready for use.")
        return 0
    else:
        print("\n❌ Some tests failed. Please check the output above for details.")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)