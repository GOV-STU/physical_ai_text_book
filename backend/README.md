# Book Embeddings Pipeline

A pipeline for ingesting Docusaurus URLs, generating embeddings using Cohere models, and storing them in Qdrant vector database for RAG (Retrieval-Augmented Generation) applications.

## Features

- **URL Ingestion**: Crawls and extracts content from Docusaurus and other documentation sites
- **Text Processing**: Cleans and processes HTML content to extract meaningful text
- **Content Chunking**: Segments text into appropriate chunks with overlap for context preservation
- **Embedding Generation**: Uses Cohere's API to generate high-quality embeddings
- **Vector Storage**: Stores embeddings in Qdrant vector database with metadata
- **Configuration Management**: Supports environment variables and YAML configuration files
- **Error Handling**: Robust error handling with retry mechanisms
- **Performance Monitoring**: Built-in timing and performance metrics

## Prerequisites

- Python 3.9+
- uv package manager
- Cohere API key
- Qdrant Cloud account and API key

## Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd <repository-name>
```

### 2. Navigate to Backend Directory

```bash
cd backend
```

### 3. Install Dependencies

```bash
# Using pip
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

Create a `.env` file in the backend directory with the following content:

```env
# Cohere API Configuration
COHERE_API_KEY=your_cohere_api_key_here

# Qdrant Configuration
QDRANT_URL=your_qdrant_cluster_url_here
QDRANT_API_KEY=your_qdrant_api_key_here

# Processing Configuration
CHUNK_SIZE=512
CHUNK_OVERLAP=50
MAX_RETRIES=3
REQUEST_TIMEOUT=30
BATCH_SIZE=10
RATE_LIMIT_DELAY=1.0

# Target URL to process
TARGET_URL=https://physical-ai-text-book-sigma.vercel.app/

# Qdrant Collection Name
QDRANT_COLLECTION_NAME=document_embeddings
```

### 5. Get API Keys

To run this pipeline, you need two API keys:

**Cohere API Key:**
1. Go to [https://dashboard.cohere.com/](https://dashboard.cohere.com/)
2. Sign up or log in to your account
3. Navigate to the API keys section
4. Create a new API key and copy it to your .env file

**Qdrant API Key:**
1. Go to [https://cloud.qdrant.io/](https://cloud.qdrant.io/)
2. Sign up for a free account
3. Create a new cluster
4. Copy the cluster URL and API key to your .env file

## Usage

### Command Line Interface

Run the ingestion pipeline with one or more URLs:

```bash
# Basic usage
python main.py --urls https://docusaurus.io/docs

# Multiple URLs
python main.py --urls https://docusaurus.io/docs https://vitepress.dev/guide

# Custom chunk size and overlap
python main.py --urls https://example.com/docs --chunk-size 768 --chunk-overlap 75

# Verbose logging
python main.py --urls https://example.com/docs --verbose
```

### Configuration Options

You can also specify configuration options:

- `--urls`: One or more URLs to process (required)
- `--chunk-size`: Size of text chunks (default: 512)
- `--chunk-overlap`: Overlap between chunks (default: 50)
- `--batch-size`: Number of items to process in each batch (default: 10)
- `--config`: Path to configuration file (YAML format)
- `--verbose`: Enable verbose logging

### Using Configuration File

Instead of command-line arguments, you can use a YAML configuration file:

```yaml
cohere:
  api_key: "your_cohere_api_key"
  model: "embed-multilingual-v2.0"

qdrant:
  url: "your_qdrant_cluster_url"
  api_key: "your_qdrant_api_key"
  collection_name: "document_embeddings"

processing:
  chunk_size: 512
  chunk_overlap: 50
  max_retries: 3
  request_timeout: 30
  batch_size: 10
  rate_limit_delay: 1.0
```

Then run:

```bash
python main.py --urls https://example.com/docs --config config.yaml
```

## Architecture

The pipeline consists of the following components:

- **URL Fetcher**: Downloads and parses HTML content from URLs
- **Text Cleaner**: Extracts clean text content from HTML, preserving important elements
- **Chunker**: Segments text into appropriately sized chunks with overlap
- **Embedder**: Generates embeddings using Cohere's API
- **Storage**: Manages Qdrant vector database operations
- **Pipeline Orchestrator**: Coordinates all components in the processing flow

## API Integration

The pipeline can also be used programmatically:

```python
from src.config import ConfigManager
from src.pipeline import PipelineOrchestrator

# Initialize configuration
config = ConfigManager()

# Create pipeline orchestrator
pipeline = PipelineOrchestrator(config)

# Run the pipeline
results = pipeline.run_pipeline(['https://example.com/docs'])
print(f"Success rate: {results['success_rate']:.2f}%")
```

## Testing Embedding Quality

You can test the quality of stored embeddings using the test interface:

```python
from src.config import ConfigManager
from src.test_interface import TestInterface

config = ConfigManager()
test_interface = TestInterface(config)

# Test a specific query
results = test_interface.test_query("How to set up the development environment?")
print(f"Found {len(results)} relevant chunks")

# Run basic quality tests
quality_results = test_interface.run_basic_quality_tests()
print(f"Success rate: {quality_results['quality_metrics']['success_rate']:.2f}")
```

## Troubleshooting

### Common Issues

1. **API Key Errors**: Ensure your Cohere and Qdrant API keys are correct and have proper permissions
2. **URL Access Issues**: Check that the URLs are publicly accessible and not blocked by robots.txt
3. **Memory Issues**: For very large documents, reduce the batch size or increase system memory
4. **Rate Limiting**: If you get rate limit errors, increase the `rate_limit_delay` in configuration

### Logging

The application uses Python's logging module. You can enable verbose logging with the `--verbose` flag or by setting the log level in your configuration.

## Performance

The pipeline includes built-in performance monitoring. When running, you'll see timing information for each processing step:

- URL fetching time
- Text cleaning time
- Chunking time
- Embedding generation time
- Storage time
- Overall pipeline execution time

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

[Specify your license here]