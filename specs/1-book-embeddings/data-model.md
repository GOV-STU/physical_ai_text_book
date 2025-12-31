# Data Model: URL Ingestion & Embedding Pipeline

**Feature**: Book Embeddings for RAG System
**Created**: 2025-12-30

## Entity: DocumentChunk

### Description
Represents a segment of text extracted from a crawled URL with associated embedding vector and metadata.

### Fields
- **id** (string, required): Unique identifier for the chunk (UUID format)
- **source_url** (string, required): Original URL where content was found
- **content** (string, required): Cleaned text content of the chunk (max 1024 characters)
- **embedding** (vector, required): Numerical embedding vector from Cohere API
- **chunk_index** (integer, required): Sequential position of chunk within original document
- **total_chunks** (integer, required): Total number of chunks from the original document
- **document_title** (string, optional): Title of the original document
- **headings** (array[string], optional): Headings hierarchy within the chunk
- **created_at** (datetime, required): Timestamp of chunk creation
- **word_count** (integer, optional): Number of words in the content
- **hash** (string, optional): Content hash for duplicate detection

### Relationships
- Belongs to one ProcessingJob (via job_id in metadata)
- Stored in Qdrant collection as a vector point

### Validation Rules
- content must be between 10 and 1024 characters
- embedding must be a valid vector from Cohere API
- chunk_index must be >= 0 and < total_chunks
- source_url must be a valid URL format

## Entity: ProcessingJob

### Description
Represents an ingestion job that processes multiple URLs and tracks the progress of the embedding pipeline.

### Fields
- **job_id** (string, required): Unique identifier for the job (UUID format)
- **urls** (array[string], required): List of URLs to process
- **status** (enum, required): Current status (pending, processing, completed, failed)
- **progress** (object, required): Progress tracking object
  - processed: number of URLs successfully processed
  - failed: number of URLs that failed to process
  - total: total number of URLs in the job
- **config** (object, required): Configuration parameters used for this job
  - chunk_size: size of text chunks
  - chunk_overlap: overlap between chunks
  - embedding_model: model used for embeddings
- **started_at** (datetime, required): Job start timestamp
- **completed_at** (datetime, optional): Job completion timestamp
- **error_log** (array[object], optional): List of errors encountered during processing
  - url: URL that failed
  - error: Error message
  - timestamp: When error occurred

### Relationships
- Contains many DocumentChunks (via metadata reference)
- Associated with Qdrant collection name

### Validation Rules
- urls array must contain at least 1 valid URL
- status must be one of the allowed enum values
- progress counts must be consistent (processed + failed <= total)

## Entity: EmbeddingVector

### Description
Represents the vector embedding data stored in Qdrant, containing the numerical representation of text content.

### Fields (Qdrant Point Structure)
- **id** (string, required): Unique identifier for the vector point
- **vector** (array[float], required): The embedding vector values (dimension depends on model)
- **payload** (object, required): Associated metadata and content
  - content: original text content
  - source_url: original URL
  - document_title: document title
  - chunk_index: position in document
  - headings: headings hierarchy
  - created_at: creation timestamp
  - word_count: number of words
  - hash: content hash

### Relationships
- Corresponds to one DocumentChunk (via id mapping)
- Belongs to one Qdrant collection

### Validation Rules
- vector must match the expected dimension for the embedding model
- payload must contain required fields as defined
- id must be unique within the collection

## Entity: Configuration

### Description
Represents the configuration parameters for the embedding pipeline.

### Fields
- **cohere_api_key** (string, required): API key for Cohere service
- **qdrant_url** (string, required): URL for Qdrant Cloud instance
- **qdrant_api_key** (string, required): API key for Qdrant Cloud
- **chunk_size** (integer, optional): Size of text chunks (default: 512)
- **chunk_overlap** (integer, optional): Overlap between chunks (default: 50)
- **embedding_model** (string, optional): Cohere model to use (default: embed-multilingual-v2.0)
- **max_retries** (integer, optional): Maximum retry attempts for failed operations (default: 3)
- **request_timeout** (integer, optional): Request timeout in seconds (default: 30)
- **batch_size** (integer, optional): Number of items to process in each batch (default: 10)
- **rate_limit_delay** (float, optional): Delay between requests in seconds (default: 1.0)

### Relationships
- Used by ProcessingJob instances
- Applied to DocumentChunk generation

### Validation Rules
- API keys must be non-empty strings
- Numeric values must be positive
- embedding_model must be a valid Cohere model name
- batch_size must be between 1 and 100

## Collection Schema: Qdrant Vector Database

### Collection Name
`document_embeddings`

### Vector Configuration
- **Size**: Depends on Cohere model (typically 768 for embed-multilingual-v2.0)
- **Distance**: Cosine similarity

### Payload Schema
```
{
  "content": "string",
  "source_url": "string",
  "document_title": "string",
  "chunk_index": "integer",
  "headings": "array<string>",
  "created_at": "string (ISO date)",
  "word_count": "integer",
  "hash": "string"
}
```

### Indexing Strategy
- Index on `source_url` for efficient URL-based queries
- Index on `document_title` for document-based filtering
- Enable full-text search on `content` field