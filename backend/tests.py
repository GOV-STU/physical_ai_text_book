"""
Unit tests for the Book Embeddings Pipeline core components.
"""
import unittest
from unittest.mock import Mock, patch, MagicMock
import tempfile
import os

from src.url_fetcher import URLFetcher
from src.text_cleaner import TextCleaner
from src.chunker import Chunker, TextChunk
from src.embedder import Embedder
from src.storage import Storage
from src.config import ConfigManager
from src.pipeline import PipelineOrchestrator


class TestURLFetcher(unittest.TestCase):
    """Test cases for URLFetcher class."""

    def setUp(self):
        self.fetcher = URLFetcher(timeout=10, max_retries=2, rate_limit_delay=0.1)

    def test_is_valid_url_valid(self):
        """Test URL validation with valid URLs."""
        valid_urls = [
            "https://example.com",
            "http://example.com",
            "https://subdomain.example.com/path",
            "https://example.com:8080/path?query=value"
        ]

        for url in valid_urls:
            with self.subTest(url=url):
                self.assertTrue(self.fetcher.is_valid_url(url))

    def test_is_valid_url_invalid(self):
        """Test URL validation with invalid URLs."""
        invalid_urls = [
            "",
            "not-a-url",
            "ftp://example.com",
            "just-a-string",
            "http://",
            "https://"
        ]

        for url in invalid_urls:
            with self.subTest(url=url):
                self.assertFalse(self.fetcher.is_valid_url(url))

    def test_validate_urls(self):
        """Test URL validation for a list of URLs."""
        urls = [
            "https://valid-url.com",
            "invalid-url",
            "http://another-valid.com",
            "also-invalid"
        ]

        valid_urls = self.fetcher.validate_urls(urls)
        self.assertEqual(len(valid_urls), 2)
        self.assertIn("https://valid-url.com", valid_urls)
        self.assertIn("http://another-valid.com", valid_urls)


class TestTextCleaner(unittest.TestCase):
    """Test cases for TextCleaner class."""

    def setUp(self):
        self.cleaner = TextCleaner()

    def test_clean_text(self):
        """Test text cleaning functionality."""
        raw_text = "  This   is  a   test  text.  \n\n  With  extra   spaces.  "
        cleaned = self.cleaner.clean_text(raw_text)

        # Should normalize spaces and remove extra whitespace
        self.assertEqual(cleaned, "This is a test text. With extra spaces.")

    def test_extract_main_content(self):
        """Test extraction of main content from HTML."""
        html = """
        <html>
            <head><title>Test Title</title></head>
            <body>
                <nav>Navigation</nav>
                <header>Header</header>
                <main>
                    <article>
                        <h1>Main Content</h1>
                        <p>This is the main content we want to extract.</p>
                    </article>
                </main>
                <footer>Footer</footer>
            </body>
        </html>
        """

        content = self.cleaner.extract_main_content(html)
        self.assertIn("main content we want to extract", content.lower())
        self.assertNotIn("navigation", content.lower())
        self.assertNotIn("header", content.lower())
        self.assertNotIn("footer", content.lower())


class TestChunker(unittest.TestCase):
    """Test cases for Chunker class."""

    def setUp(self):
        self.chunker = Chunker(chunk_size=100, chunk_overlap=20)

    def test_chunk_text(self):
        """Test text chunking functionality."""
        text = "This is a test sentence. " * 20  # Create a longer text
        source_url = "https://example.com/test"

        chunks = self.chunker.chunk_text(text, source_url)

        # Should create multiple chunks
        self.assertGreater(len(chunks), 1)

        # Each chunk should have content
        for chunk in chunks:
            self.assertIsInstance(chunk, TextChunk)
            self.assertGreater(len(chunk.content), 0)
            self.assertEqual(chunk.source_url, source_url)

    def test_chunk_empty_text(self):
        """Test chunking with empty text."""
        chunks = self.chunker.chunk_text("", "https://example.com/test")
        self.assertEqual(len(chunks), 0)

    def test_chunk_short_text(self):
        """Test chunking with text shorter than chunk size."""
        short_text = "Short text."
        chunks = self.chunker.chunk_text(short_text, "https://example.com/test")

        self.assertEqual(len(chunks), 1)
        self.assertEqual(chunks[0].content, short_text)


class TestConfigManager(unittest.TestCase):
    """Test cases for ConfigManager class."""

    def setUp(self):
        # Create a temporary config file for testing
        self.temp_config = tempfile.NamedTemporaryFile(mode='w', suffix='.yaml', delete=False)
        self.temp_config.write("""
cohere:
  api_key: test_api_key
  model: test_model
qdrant:
  url: test_url
  api_key: test_api_key
  collection_name: test_collection
processing:
  chunk_size: 256
  chunk_overlap: 25
""")
        self.temp_config.close()

    def tearDown(self):
        os.unlink(self.temp_config.name)

    def test_load_from_file(self):
        """Test loading configuration from file."""
        config_manager = ConfigManager(config_file=self.temp_config.name)

        self.assertEqual(config_manager.get('cohere.api_key'), 'test_api_key')
        self.assertEqual(config_manager.get('qdrant.collection_name'), 'test_collection')
        self.assertEqual(config_manager.get('processing.chunk_size'), 256)

    @patch.dict(os.environ, {
        'COHERE_API_KEY': 'env_api_key',
        'QDRANT_URL': 'env_url',
        'CHUNK_SIZE': '512'
    })
    def test_load_from_environment(self):
        """Test loading configuration from environment variables."""
        config_manager = ConfigManager()

        self.assertEqual(config_manager.get('cohere.api_key'), 'env_api_key')
        self.assertEqual(config_manager.get('qdrant.url'), 'env_url')
        self.assertEqual(config_manager.get('processing.chunk_size'), 512)

    def test_validation(self):
        """Test configuration validation."""
        config_manager = ConfigManager()

        # Mock the required values to test validation
        config_manager.set('cohere.api_key', 'test_key')
        config_manager.set('qdrant.url', 'test_url')
        config_manager.set('qdrant.api_key', 'test_api_key')

        validation_results = config_manager.validate()

        # These required fields should be valid
        self.assertTrue(validation_results['cohere.api_key'])
        self.assertTrue(validation_results['qdrant.url'])
        self.assertTrue(validation_results['qdrant.api_key'])


class TestPipelineOrchestrator(unittest.TestCase):
    """Test cases for PipelineOrchestrator class."""

    @patch('src.config.ConfigManager')
    def test_initialization(self, mock_config_manager):
        """Test pipeline orchestrator initialization."""
        # Mock configuration
        mock_config = Mock()
        mock_config.get_cohere_config.return_value = {
            'api_key': 'test_key',
            'model': 'test_model'
        }
        mock_config.get_qdrant_config.return_value = {
            'url': 'test_url',
            'api_key': 'test_api_key',
            'collection_name': 'test_collection'
        }
        mock_config.get_processing_config.return_value = {
            'request_timeout': 30,
            'max_retries': 3,
            'rate_limit_delay': 1.0,
            'chunk_size': 512,
            'chunk_overlap': 50,
            'batch_size': 10
        }

        orchestrator = PipelineOrchestrator(mock_config)

        # Check that components were initialized
        self.assertIsNotNone(orchestrator.url_fetcher)
        self.assertIsNotNone(orchestrator.text_cleaner)
        self.assertIsNotNone(orchestrator.chunker)
        self.assertIsNotNone(orchestrator.embedder)
        self.assertIsNotNone(orchestrator.storage)


def run_tests():
    """Run all tests."""
    # Create a test suite
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromModule(__name__)

    # Run the tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    exit(0 if success else 1)