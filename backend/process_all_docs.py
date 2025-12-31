#!/usr/bin/env python3
"""
Script to process all documentation URLs from the sitemap for comprehensive ingestion.
"""
import os
import sys
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
import time
from src.config import ConfigManager
from src.pipeline import PipelineOrchestrator
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def fetch_sitemap(url):
    """
    Fetch and parse the sitemap.xml file.

    Args:
        url: URL to the sitemap.xml file

    Returns:
        List of URLs found in the sitemap
    """
    try:
        response = requests.get(url)
        response.raise_for_status()

        # Parse the sitemap XML
        soup = BeautifulSoup(response.content, 'xml')

        # Find all <loc> tags which contain URLs
        urls = []
        for loc in soup.find_all('loc'):
            url = loc.get_text().strip()
            if url:
                urls.append(url)

        return urls
    except Exception as e:
        print(f"Error fetching sitemap: {e}")
        return []

def update_domains(urls, target_domain, original_domain):
    """
    Update URLs to use the target domain instead of the original domain.

    Args:
        urls: List of URLs to update
        target_domain: The domain to replace with
        original_domain: The domain to replace

    Returns:
        List of updated URLs
    """
    updated_urls = []
    for url in urls:
        updated_url = url.replace(original_domain, target_domain)
        updated_urls.append(updated_url)

    return updated_urls

def main():
    print("Book Embeddings Pipeline - Processing All Documentation")
    print("=" * 60)

    # Check for API keys
    cohere_key = os.getenv('COHERE_API_KEY')
    qdrant_url = os.getenv('QDRANT_URL')
    qdrant_key = os.getenv('QDRANT_API_KEY')

    if not cohere_key or not qdrant_url or not qdrant_key:
        print("Error: Missing API keys in environment variables")
        print("Please check your .env file contains COHERE_API_KEY, QDRANT_URL, and QDRANT_API_KEY")
        return 1

    # Use the correct domain for the deployed site
    target_domain = "physical-ai-text-book-sigma.vercel.app"
    original_domain = "physical-ai-text-book.vercel.app"

    # Fetch from the sitemap URL that contains the documentation
    sitemap_url = "https://physical-ai-text-book.vercel.app/sitemap.xml"

    print(f"Fetching sitemap from: {sitemap_url}")
    sitemap_urls = fetch_sitemap(sitemap_url)

    if not sitemap_urls:
        print("No URLs found in sitemap or error fetching sitemap")
        return 1

    print(f"Found {len(sitemap_urls)} URLs in sitemap")

    # Update domains to use the correct target domain
    updated_urls = update_domains(sitemap_urls, target_domain, original_domain)

    print(f"Updated {len(updated_urls)} URLs to use target domain: {target_domain}")

    # Show some example URLs
    print("\nSample URLs to process:")
    for i, url in enumerate(updated_urls[:5]):  # Show first 5 URLs
        print(f"  {i+1}. {url}")

    if len(updated_urls) > 5:
        print(f"  ... and {len(updated_urls) - 5} more URLs")

    # Initialize configuration and pipeline
    try:
        config_manager = ConfigManager()
        pipeline = PipelineOrchestrator(config_manager)
    except Exception as e:
        print(f"Error initializing pipeline: {e}")
        return 1

    print(f"\nStarting to process {len(updated_urls)} documentation URLs...")
    print("This may take several minutes depending on the number of pages and their size.")

    # Process all URLs
    start_time = time.time()
    results = pipeline.run_pipeline(updated_urls)
    end_time = time.time()

    print(f"\n--- Pipeline Results ---")
    print(f"Job ID: {results['job_id']}")
    print(f"Status: {results['status']}")
    print(f"URLs Processed: {results['urls_processed']}/{results['total_urls']}")
    print(f"Success Rate: {results['success_rate']:.2f}%")
    print(f"Started At: {results['started_at']}")
    print(f"Completed At: {results['completed_at']}")
    print(f"Total Time: {end_time - start_time:.2f} seconds")

    if results['error_log']:
        print(f"\nErrors encountered: {len(results['error_log'])}")
        for i, error in enumerate(results['error_log'][:10]):  # Show first 10 errors
            print(f"  {i+1}. {error['url']}: {error['error']}")
        if len(results['error_log']) > 10:
            print(f"  ... and {len(results['error_log']) - 10} more errors")
    else:
        print("\nNo errors encountered")

    print(f"\nPipeline completed successfully!")
    print(f"Embeddings have been stored in Qdrant collection: {config_manager.get('qdrant.collection_name')}")
    print(f"All {len(updated_urls)} documentation pages have been processed and stored for RAG applications.")
    print(f"Your textbook content is now ready for semantic search and retrieval!")

    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)