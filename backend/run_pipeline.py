#!/usr/bin/env python3
"""
Script to run the Book Embeddings Pipeline with the deployed URL.
"""
import os
import sys
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def check_api_keys():
    """Check if API keys are properly configured."""
    cohere_key = os.getenv('COHERE_API_KEY')
    qdrant_url = os.getenv('QDRANT_URL')
    qdrant_key = os.getenv('QDRANT_API_KEY')

    missing_keys = []
    if not cohere_key or cohere_key == 'your_cohere_api_key_here':
        missing_keys.append('COHERE_API_KEY')
    if not qdrant_url or qdrant_url == 'your_qdrant_cluster_url_here':
        missing_keys.append('QDRANT_URL')
    if not qdrant_key or qdrant_key == 'your_qdrant_api_key_here':
        missing_keys.append('QDRANT_API_KEY')

    return missing_keys

def main():
    print("Book Embeddings Pipeline - Deployed URL Processing")
    print("=" * 50)

    # Check if API keys are configured
    missing_keys = check_api_keys()

    if missing_keys:
        print(f"Configuration Error: Missing API keys - {', '.join(missing_keys)}")
        print("\nTo run this pipeline, you need to:")
        print("1. Get a Cohere API key from https://dashboard.cohere.com/")
        print("2. Set up a Qdrant Cloud account at https://cloud.qdrant.io/")
        print("3. Update the .env file with your actual API keys")
        print("\nAfter setting up your API keys, run this script again.")
        return 1

    # If we have the API keys, import the modules and run the pipeline
    try:
        from src.config import ConfigManager
        from src.pipeline import PipelineOrchestrator

        # Get the target URL from environment or use default
        target_url = os.getenv('TARGET_URL', 'https://physical-ai-text-book-sigma.vercel.app/')

        print(f"Processing URL: {target_url}")
        print("Initializing configuration...")

        # Create configuration manager
        config_manager = ConfigManager()

        # Validate configuration
        validation_results = config_manager.validate()
        if not all(validation_results.values()):
            print(f"Configuration validation failed: {validation_results}")
            return 1

        print("Configuration validated successfully")
        print("Creating pipeline orchestrator...")

        # Create pipeline orchestrator
        pipeline = PipelineOrchestrator(config_manager)

        print("Running pipeline...")
        print("(This may take several minutes depending on the size of the website)")

        # Run the pipeline
        results = pipeline.run_pipeline([target_url])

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
        else:
            print("\nNo errors encountered")

        print(f"\nPipeline completed successfully!")
        print(f"Embeddings have been stored in Qdrant collection: {config_manager.get('qdrant.collection_name')}")

        return 0

    except ImportError as e:
        print(f"Import error: {e}")
        print("Make sure you're running this from the backend directory and all dependencies are installed.")
        return 1
    except Exception as e:
        print(f"Error running pipeline: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)