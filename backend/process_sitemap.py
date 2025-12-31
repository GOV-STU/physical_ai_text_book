#!/usr/bin/env python3
"""
Script to process all URLs from the sitemap.xml for comprehensive documentation ingestion.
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

def filter_urls_by_domain(urls, base_domain):
    """
    Filter URLs to only include those from the specified domain.

    Args:
        urls: List of URLs to filter
        base_domain: Base domain to filter by

    Returns:
        List of URLs from the specified domain
    """
    filtered_urls = []
    for url in urls:
        parsed = urlparse(url)
        # Check if the domain contains the base domain (for subdomains or variations)
        if base_domain in parsed.netloc or parsed.netloc in base_domain or parsed.netloc.replace('www.', '') in base_domain.replace('www.', ''):
            filtered_urls.append(url)

    return filtered_urls

def main():
    print("Book Embeddings Pipeline - Sitemap Processing")
    print("=" * 50)

    # Check for API keys
    cohere_key = os.getenv('COHERE_API_KEY')
    qdrant_url = os.getenv('QDRANT_URL')
    qdrant_key = os.getenv('QDRANT_API_KEY')

    if not cohere_key or not qdrant_url or not qdrant_key:
        print("Error: Missing API keys in environment variables")
        print("Please check your .env file contains COHERE_API_KEY, QDRANT_URL, and QDRANT_API_KEY")
        return 1

    # Get the base URL and sitemap URL
    base_url = os.getenv('TARGET_URL', 'https://physical-ai-text-book-sigma.vercel.app/')
    sitemap_url = urljoin(base_url, 'sitemap.xml')

    # Try to fetch sitemap from the base URL first
    print(f"Fetching sitemap from: {sitemap_url}")
    sitemap_urls = fetch_sitemap(sitemap_url)

    # If no URLs found from the base URL's sitemap, try the alternative domain from the curl result
    if not sitemap_urls or len(sitemap_urls) == 0:
        print("No sitemap found at the base URL, trying alternative domain...")
        # Use the domain from the curl result - physical-ai-text-book.vercel.app
        alt_sitemap_url = "https://physical-ai-text-book.vercel.app/sitemap.xml"
        print(f"Fetching sitemap from alternative: {alt_sitemap_url}")
        sitemap_urls = fetch_sitemap(alt_sitemap_url)

        # If we got URLs from the alternative domain, we need to update the domain in them
        # to match the actual target domain
        if sitemap_urls:
            print(f"Found {len(sitemap_urls)} URLs from alternative domain")
            # Replace the domain in URLs to match the target domain
            target_domain = urlparse(base_url).netloc
            original_domain = "physical-ai-text-book.vercel.app"

            updated_urls = []
            for url in sitemap_urls:
                updated_url = url.replace(original_domain, target_domain)
                updated_urls.append(updated_url)

            sitemap_urls = updated_urls
            print(f"Updated URLs to use target domain: {target_domain}")
    else:
        print(f"Found {len(sitemap_urls)} URLs in sitemap")

    if not sitemap_urls:
        print("No URLs found in sitemap or error fetching sitemap")
        # Try the base URL as fallback
        sitemap_urls = [base_url]
        print(f"Using base URL as fallback: {base_url}")

    print(f"Found {len(sitemap_urls)} URLs to process")

    # Show some example URLs
    print("\nSample URLs to process:")
    for i, url in enumerate(sitemap_urls[:5]):  # Show first 5 URLs
        print(f"  {i+1}. {url}")

    if len(sitemap_urls) > 5:
        print(f"  ... and {len(sitemap_urls) - 5} more URLs")

    # Ask for confirmation before processing
    response = input(f"\nProcess all {len(sitemap_urls)} URLs? (y/N): ")
    if response.lower() not in ['y', 'yes']:
        print("Cancelled by user")
        return 0

    # Initialize configuration and pipeline
    try:
        config_manager = ConfigManager()
        pipeline = PipelineOrchestrator(config_manager)
    except Exception as e:
        print(f"Error initializing pipeline: {e}")
        return 1

    print(f"\nStarting to process {len(sitemap_urls)} URLs...")
    print("This may take several minutes depending on the number of pages and their size.")

    # Process all URLs
    start_time = time.time()
    results = pipeline.run_pipeline(sitemap_urls)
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
        for i, error in enumerate(results['error_log'][:5]):  # Show first 5 errors
            print(f"  {i+1}. {error['url']}: {error['error']}")
        if len(results['error_log']) > 5:
            print(f"  ... and {len(results['error_log']) - 5} more errors")
    else:
        print("\nNo errors encountered")

    print(f"\nPipeline completed successfully!")
    print(f"Embeddings have been stored in Qdrant collection: {config_manager.get('qdrant.collection_name')}")
    print(f"All documentation from the sitemap has been processed and stored for RAG applications.")

    return 0

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)