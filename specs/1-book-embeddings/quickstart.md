# Quickstart Guide: URL Ingestion & Embedding Pipeline

**Feature**: Book Embeddings for RAG System
**Created**: 2025-12-30

## Prerequisites

- Python 3.9 or higher
- `uv` package manager installed
- Cohere API key
- Qdrant Cloud account and API key
- Git (for cloning the repository)

## Setup Instructions

### 1. Clone the Repository
```bash
git clone <repository-url>
cd <repository-name>
git checkout 1-book-embeddings
```

### 2. Navigate to Backend Directory
```bash
cd backend
```

### 3. Initialize Project with uv
```bash
# Create virtual environment
uv venv

# Activate virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
uv pip install cohere qdrant-client beautifulsoup4 requests python-dotenv lxml
```

### 4. Set Up Environment Variables
Create a `.env` file in the backend directory with the following content:

```env
COHERE_API_KEY=your_cohere_api_key_here
QDRANT_URL=your_qdrant_cluster_url_here
QDRANT_API_KEY=your_qdrant_api_key_here
CHUNK_SIZE=512
CHUNK_OVERLAP=50
MAX_RETRIES=3
REQUEST_TIMEOUT=30
BATCH_SIZE=10
```

## Running the Pipeline

### Basic Usage
```bash
# Run the ingestion pipeline with default settings
python main.py --urls https://example-docusaurus-site.com

# Run with multiple URLs
python main.py --urls https://site1.com/docs https://site2.com/docs

# Run with custom chunk size
python main.py --urls https://example.com/docs --chunk-size 1024
```

### Command Line Options
```bash
python main.py --help
```

Available options:
- `--urls`: One or more URLs to process (required)
- `--chunk-size`: Size of text chunks (default: 512)
- `--chunk-overlap`: Overlap between chunks (default: 50)
- `--batch-size`: Number of items to process in each batch (default: 10)
- `--config`: Path to configuration file (optional, defaults will be used if not provided)

## Configuration File Format

You can also use a configuration file instead of command-line arguments. Create a `config.yaml` file:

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

## Sample Usage Examples

### Example 1: Process a Single Docusaurus Site
```bash
python main.py --urls https://docusaurus.io/docs
```

### Example 2: Process Multiple Sites with Custom Settings
```bash
python main.py \
  --urls https://docusaurus.io/docs https://vitepress.dev/guide \
  --chunk-size 768 \
  --chunk-overlap 75
```

### Example 3: Use Configuration File
```bash
python main.py --urls https://example.com/docs --config my-config.yaml
```

## Expected Output

When the pipeline runs successfully, you should see:

1. **Progress indicators**: Shows which URLs are being processed
2. **Chunking information**: Number of chunks created from each document
3. **Embedding progress**: Status of embedding generation
4. **Storage confirmation**: Confirmation that embeddings are stored in Qdrant
5. **Summary report**: Final statistics of the ingestion job

Example output:
```
Starting ingestion job for 2 URLs...
Processing: https://example.com/docs/intro
  - Extracted 1200 words from document
  - Created 3 chunks of size 512
  - Generated embeddings for 3 chunks
  - Stored chunks in Qdrant collection
Processing: https://example.com/docs/setup
  - Extracted 800 words from document
  - Created 2 chunks of size 512
  - Generated embeddings for 2 chunks
  - Stored chunks in Qdrant collection

Ingestion completed successfully!
- Total URLs processed: 2
- Total chunks created: 5
- Total embeddings stored: 5
- Job completed in 45 seconds
```

## Troubleshooting

### Common Issues

1. **API Key Errors**: Ensure your Cohere and Qdrant API keys are correct and have proper permissions
2. **URL Access Issues**: Check that the URLs are publicly accessible and not blocked by robots.txt
3. **Memory Issues**: For very large documents, reduce the batch size or increase system memory
4. **Rate Limiting**: If you get rate limit errors, increase the `rate_limit_delay` in configuration

### Verifying Installation

To verify that all dependencies are correctly installed:

```bash
python -c "import cohere, qdrant_client, bs4, requests; print('All dependencies installed successfully')"
```

## Next Steps

1. **Test the ingestion pipeline** with your target documentation sites
2. **Verify embeddings** are stored correctly in Qdrant
3. **Test search functionality** to ensure semantic search works as expected
4. **Monitor performance** and adjust configuration as needed for your specific use case