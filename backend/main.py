#!/usr/bin/env python3
"""
Command-line interface for the Book Embeddings Pipeline.
"""
import sys
import argparse
from typing import List
import logging

from src.config import ConfigManager
from src.pipeline import PipelineOrchestrator
from src.utils.logger import setup_root_logger


def create_parser() -> argparse.ArgumentParser:
    """
    Create and configure the argument parser.

    Returns:
        Configured argument parser
    """
    parser = argparse.ArgumentParser(
        description="Book Embeddings Pipeline - Ingest Docusaurus URLs, generate embeddings, and store in Qdrant",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s --urls https://docusaurus.io/docs
  %(prog)s --urls https://docusaurus.io/docs https://vitepress.dev/guide
  %(prog)s --urls https://example.com/docs --chunk-size 768 --chunk-overlap 75
        """
    )

    parser.add_argument(
        '--urls',
        nargs='+',
        required=True,
        help='One or more URLs to process'
    )

    parser.add_argument(
        '--chunk-size',
        type=int,
        default=512,
        help='Size of text chunks (default: 512)'
    )

    parser.add_argument(
        '--chunk-overlap',
        type=int,
        default=50,
        help='Overlap between chunks (default: 50)'
    )

    parser.add_argument(
        '--batch-size',
        type=int,
        default=10,
        help='Number of items to process in each batch (default: 10)'
    )

    parser.add_argument(
        '--config',
        type=str,
        help='Path to configuration file (YAML format)'
    )

    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )

    return parser


def main():
    """
    Main entry point for the Book Embeddings Pipeline CLI.
    """
    import signal

    # Parse command line arguments
    parser = create_parser()
    args = parser.parse_args()

    # Set up logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    setup_root_logger(level=log_level)

    # Create configuration manager
    try:
        config_manager = ConfigManager(config_file=args.config)

        # Validate required configuration
        validation_results = config_manager.validate()
        missing_fields = [field for field, valid in validation_results.items() if not valid]

        if missing_fields:
            print(f"Error: Missing required configuration fields: {', '.join(missing_fields)}")
            print("Please set the required environment variables or provide a config file.")
            sys.exit(1)

        # Update processing configuration from command line arguments
        config_manager.set('processing.chunk_size', args.chunk_size)
        config_manager.set('processing.chunk_overlap', args.chunk_overlap)
        config_manager.set('processing.batch_size', args.batch_size)

    except Exception as e:
        print(f"Error initializing configuration: {str(e)}")
        sys.exit(1)

    # Create pipeline orchestrator
    try:
        pipeline = PipelineOrchestrator(config_manager)
    except Exception as e:
        print(f"Error initializing pipeline: {str(e)}")
        sys.exit(1)

    # Set up signal handlers for graceful shutdown
    def signal_handler(signum, frame):
        print(f"\nReceived signal {signum}. Initiating graceful shutdown...")
        print("Please wait for current operations to complete...")
        # In a real implementation, you might want to add logic here to stop processing gracefully
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)  # Handle Ctrl+C
    signal.signal(signal.SIGTERM, signal_handler)  # Handle termination signal

    # Run the pipeline
    try:
        print(f"Starting ingestion pipeline for {len(args.urls)} URLs...")
        print(f"Configuration: chunk_size={args.chunk_size}, chunk_overlap={args.chunk_overlap}, batch_size={args.batch_size}")

        results = pipeline.run_pipeline(args.urls)

        # Print results
        print("\n--- Pipeline Results ---")
        print(f"Job ID: {results['job_id']}")
        print(f"Status: {results['status']}")
        print(f"URLs Processed: {results['urls_processed']}/{results['total_urls']}")
        print(f"Success Rate: {results['success_rate']:.2f}%")
        print(f"Started At: {results['started_at']}")
        print(f"Completed At: {results['completed_at']}")

        if results['error_log']:
            print(f"\nErrors encountered: {len(results['error_log'])}")
            for error in results['error_log']:
                print(f"  - {error['url']}: {error['error']}")

        print("\nPipeline completed successfully!")

    except KeyboardInterrupt:
        print("\nPipeline interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\nError running pipeline: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()