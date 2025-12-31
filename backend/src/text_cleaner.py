"""
Module for extracting clean text content from HTML.
"""
import re
from typing import List, Dict, Any
from bs4 import BeautifulSoup


class TextCleaner:
    """
    Extracts clean text content from HTML with focus on preserving meaningful content.
    """

    def __init__(self):
        # Patterns for cleaning text
        self.patterns_to_remove = [
            r'<script[^>]*>.*?</script>',  # JavaScript
            r'<style[^>]*>.*?</style>',    # CSS
            r'<!--.*?-->',                # HTML comments
            r'<[^>]+>',                   # HTML tags
        ]

    def clean_text(self, raw_text: str) -> str:
        """
        Clean raw text by removing unwanted elements and normalizing content.

        Args:
            raw_text: Raw text content to clean

        Returns:
            Cleaned text content
        """
        if not raw_text:
            return ""

        # Normalize whitespace
        cleaned = re.sub(r'\s+', ' ', raw_text)

        # Remove extra whitespace
        cleaned = cleaned.strip()

        # Remove code blocks that might have been captured
        cleaned = re.sub(r'```.*?```', '', cleaned, flags=re.DOTALL)
        cleaned = re.sub(r'`[^`]*`', '', cleaned)

        # Remove multiple newlines
        cleaned = re.sub(r'\n\s*\n', '\n\n', cleaned)

        return cleaned

    def extract_main_content(self, html_content: str, content_selectors: List[str] = None) -> str:
        """
        Extract main content from HTML using specific selectors for Docusaurus sites.

        Args:
            html_content: Raw HTML content
            content_selectors: List of CSS selectors to prioritize (defaults to common Docusaurus selectors)

        Returns:
            Extracted main content
        """
        if not content_selectors:
            content_selectors = [
                'article',  # Common for articles
                '.markdown',  # Docusaurus markdown content
                '.theme-doc-markdown',  # Docusaurus specific class
                '.main-wrapper',  # Common wrapper
                'main',  # Main content area
                '.container',  # Container with content
                '[role="main"]'  # ARIA role for main content
            ]

        soup = BeautifulSoup(html_content, 'html.parser')

        # Remove script and style elements
        for script in soup(["script", "style", "nav", "header", "footer"]):
            script.decompose()

        # Try to find content using specific selectors
        for selector in content_selectors:
            content_element = soup.select_one(selector)
            if content_element:
                # Get text content
                content = content_element.get_text(separator=' ', strip=True)
                if content and len(content) > 100:  # Ensure we have substantial content
                    return self.clean_text(content)

        # If no specific selector worked, try to get content from body
        body = soup.find('body')
        if body:
            content = body.get_text(separator=' ', strip=True)
            return self.clean_text(content)

        # If all else fails, return cleaned version of the entire content
        return self.clean_text(html_content)

    def extract_code_blocks(self, html_content: str) -> List[Dict[str, Any]]:
        """
        Extract code blocks from HTML content.

        Args:
            html_content: Raw HTML content

        Returns:
            List of dictionaries containing code blocks with language and content
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        code_blocks = []

        # Find all code blocks
        code_elements = soup.find_all(['code', 'pre'])

        for code_element in code_elements:
            # Get the language if specified
            language = code_element.get('class', [])
            language = [cls for cls in language if 'language-' in cls]
            if language:
                language = language[0].replace('language-', '')
            else:
                language = 'unknown'

            # Get the code content
            code_content = code_element.get_text().strip()

            if code_content:  # Only add if there's actual content
                code_blocks.append({
                    'language': language,
                    'content': code_content
                })

        return code_blocks

    def extract_headings(self, html_content: str) -> List[Dict[str, str]]:
        """
        Extract headings from HTML content.

        Args:
            html_content: Raw HTML content

        Returns:
            List of dictionaries containing headings with level and text
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        headings = []

        # Find all heading elements (h1 to h6)
        for i in range(1, 7):
            heading_elements = soup.find_all(f'h{i}')
            for heading in heading_elements:
                text = heading.get_text().strip()
                if text:
                    headings.append({
                        'level': f'h{i}',
                        'text': text
                    })

        return headings

    def process_document(self, html_content: str) -> Dict[str, Any]:
        """
        Process an entire document to extract clean text, code blocks, and headings.

        Args:
            html_content: Raw HTML content

        Returns:
            Dictionary with clean content, code blocks, and headings
        """
        # Extract main content
        main_content = self.extract_main_content(html_content)

        # Extract code blocks
        code_blocks = self.extract_code_blocks(html_content)

        # Extract headings
        headings = self.extract_headings(html_content)

        return {
            'content': main_content,
            'code_blocks': code_blocks,
            'headings': headings,
            'word_count': len(main_content.split()) if main_content else 0
        }