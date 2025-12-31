"""
Module for fetching and downloading content from URLs.
"""
import requests
from bs4 import BeautifulSoup
import time
from typing import Optional, Dict, Any, List
from urllib.parse import urljoin, urlparse
import logging
import re


class URLFetcher:
    """
    Handles crawling and downloading Docusaurus pages.
    """

    def __init__(self, timeout: int = 30, max_retries: int = 3, rate_limit_delay: float = 1.0):
        self.timeout = timeout
        self.max_retries = max_retries
        self.rate_limit_delay = rate_limit_delay
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
        self.logger = logging.getLogger(__name__)

    def is_valid_url(self, url: str) -> bool:
        """
        Validate if a URL is properly formatted.

        Args:
            url: URL to validate

        Returns:
            True if URL is valid, False otherwise
        """
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except Exception:
            return False

    def validate_urls(self, urls: List[str]) -> List[str]:
        """
        Validate a list of URLs and return only the valid ones.

        Args:
            urls: List of URLs to validate

        Returns:
            List of valid URLs
        """
        valid_urls = []
        for url in urls:
            if self.is_valid_url(url):
                valid_urls.append(url)
            else:
                self.logger.warning(f"Invalid URL skipped: {url}")
        return valid_urls

    def fetch_url(self, url: str) -> Optional[Dict[str, Any]]:
        """
        Fetch content from a single URL.

        Args:
            url: The URL to fetch

        Returns:
            Dictionary with content, title, and metadata or None if failed
        """
        for attempt in range(self.max_retries):
            try:
                response = self.session.get(url, timeout=self.timeout)
                response.raise_for_status()

                # Parse the HTML content
                soup = BeautifulSoup(response.content, 'html.parser')

                # Extract title
                title_tag = soup.find('title')
                title = title_tag.get_text().strip() if title_tag else ''

                # Extract main content - focus on Docusaurus content areas
                content_selectors = [
                    'article',  # Common for articles
                    '.markdown',  # Docusaurus markdown content
                    '.theme-doc-markdown',  # Docusaurus specific class
                    '.main-wrapper',  # Common wrapper
                    'main',  # Main content area
                    '.container',  # Container with content
                    '[role="main"]'  # ARIA role for main content
                ]

                content = ''
                for selector in content_selectors:
                    content_element = soup.select_one(selector)
                    if content_element:
                        # Remove script and style elements
                        for script in content_element(["script", "style"]):
                            script.decompose()
                        content = content_element.get_text(separator=' ', strip=True)
                        if content:
                            break

                # If no content found with specific selectors, get body text
                if not content:
                    body = soup.find('body')
                    if body:
                        for script in body(["script", "style"]):
                            script.decompose()
                        content = body.get_text(separator=' ', strip=True)

                # Get page metadata
                metadata = self._extract_metadata(soup, url)

                result = {
                    'url': url,
                    'title': title,
                    'content': content,
                    'metadata': metadata,
                    'status_code': response.status_code
                }

                # Apply rate limiting
                time.sleep(self.rate_limit_delay)

                return result

            except requests.exceptions.RequestException as e:
                self.logger.warning(f"Attempt {attempt + 1} failed for URL {url}: {str(e)}")
                if attempt == self.max_retries - 1:
                    self.logger.error(f"Failed to fetch {url} after {self.max_retries} attempts")
                    return None
                time.sleep(2 ** attempt)  # Exponential backoff
            except Exception as e:
                self.logger.error(f"Unexpected error fetching {url}: {str(e)}")
                return None

    def _extract_metadata(self, soup: BeautifulSoup, url: str) -> Dict[str, Any]:
        """
        Extract metadata from the HTML soup.

        Args:
            soup: BeautifulSoup object with parsed HTML
            url: Original URL

        Returns:
            Dictionary with extracted metadata
        """
        metadata = {
            'url': url,
            'timestamp': time.time(),
            'word_count': 0,
            'headings': [],
            'description': '',
            'keywords': []
        }

        # Extract description from meta tags
        desc_tag = soup.find('meta', attrs={'name': 'description'})
        if desc_tag:
            metadata['description'] = desc_tag.get('content', '')

        # Extract keywords from meta tags
        keywords_tag = soup.find('meta', attrs={'name': 'keywords'})
        if keywords_tag:
            metadata['keywords'] = [k.strip() for k in keywords_tag.get('content', '').split(',')]

        # Extract headings
        for i in range(1, 7):  # h1 to h6
            headings = soup.find_all(f'h{i}')
            for heading in headings:
                metadata['headings'].append({
                    'level': i,
                    'text': heading.get_text().strip()
                })

        # Count words
        if soup.body:
            text = soup.body.get_text(separator=' ', strip=True)
            metadata['word_count'] = len(text.split())

        return metadata

    def fetch_urls(self, urls: list) -> list:
        """
        Fetch content from multiple URLs.

        Args:
            urls: List of URLs to fetch

        Returns:
            List of results for each URL
        """
        results = []
        for url in urls:
            self.logger.info(f"Fetching URL: {url}")
            result = self.fetch_url(url)
            if result:
                results.append(result)
            else:
                self.logger.error(f"Failed to fetch URL: {url}")

        return results