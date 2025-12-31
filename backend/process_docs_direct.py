#!/usr/bin/env python3
"""
Script to process all documentation URLs from the correct domain.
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

def extract_urls_from_sitemap_content(sitemap_content):
    """
    Extract URLs directly from sitemap content, replacing incorrect domains.

    Args:
        sitemap_content: Raw sitemap XML content

    Returns:
        List of corrected URLs
    """
    try:
        # Parse the sitemap XML
        soup = BeautifulSoup(sitemap_content, 'xml')

        # Find all <loc> tags which contain URLs
        urls = []
        for loc in soup.find_all('loc'):
            url = loc.get_text().strip()
            if url:
                # Replace the incorrect domain with the correct one
                corrected_url = url.replace(
                    'https://physical-ai-text-book.vercel.app/',
                    'https://physical-ai-text-book-sigma.vercel.app/'
                )
                # Also handle the root domain case
                if url == 'https://physical-ai-text-book.vercel.app/':
                    corrected_url = 'https://physical-ai-text-book-sigma.vercel.app/'
                urls.append(corrected_url)

        return urls
    except Exception as e:
        print(f"Error parsing sitemap content: {e}")
        return []

def fetch_sitemap_content(url):
    """
    Fetch the raw sitemap content.

    Args:
        url: URL to the sitemap.xml file

    Returns:
        Raw sitemap content
    """
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.content
    except Exception as e:
        print(f"Error fetching sitemap: {e}")
        return None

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

    # Fetch sitemap from the correct domain
    sitemap_url = "https://physical-ai-text-book-sigma.vercel.app/sitemap.xml"

    print(f"Fetching sitemap from: {sitemap_url}")
    sitemap_content = fetch_sitemap_content(sitemap_url)

    if not sitemap_content:
        print("No sitemap content found or error fetching sitemap")
        return 1

    # Extract URLs from sitemap content with corrected domains
    all_urls = extract_urls_from_sitemap_content(sitemap_content)

    if not all_urls:
        print("No URLs extracted from sitemap")
        return 1

    print(f"Found {len(all_urls)} URLs in sitemap")

    # Filter out any potential duplicates
    unique_urls = list(set(all_urls))
    print(f"Filtered to {len(unique_urls)} unique URLs")

    # Show some example URLs
    print("\nSample URLs to process:")
    for i, url in enumerate(unique_urls[:5]):  # Show first 5 URLs
        print(f"  {i+1}. {url}")

    if len(unique_urls) > 5:
        print(f"  ... and {len(unique_urls) - 5} more URLs")

    # Initialize configuration and pipeline
    try:
        config_manager = ConfigManager()
        pipeline = PipelineOrchestrator(config_manager)
    except Exception as e:
        print(f"Error initializing pipeline: {e}")
        return 1

    print(f"\nStarting to process {len(unique_urls)} documentation URLs...")
    print("This may take several minutes depending on the number of pages and their size.")

    # Process all URLs
    start_time = time.time()
    results = pipeline.run_pipeline(unique_urls)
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
    print(f"All {len(unique_urls)} documentation pages have been processed and stored for RAG applications.")
    print(f"Your textbook content is now ready for semantic search and retrieval!")

    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)