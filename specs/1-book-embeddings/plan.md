# Implementation Plan: URL Ingestion & Embedding Pipeline

**Feature**: Book Embeddings for RAG System
**Branch**: 1-book-embeddings
**Created**: 2025-12-30
**Status**: Draft

## Technical Context

This implementation will create a backend service to ingest Docusaurus URLs, generate embeddings using Cohere models, and store them in Qdrant vector database. The system will follow modular design principles and include proper error handling and configuration management.

### Architecture Overview

- **Backend Framework**: Python with modular structure
- **Dependency Management**: uv (as requested)
- **Web Scraping**: BeautifulSoup4/lxml for HTML parsing
- **Embedding Service**: Cohere API integration
- **Vector Database**: Qdrant Cloud
- **Configuration**: Environment variables and config files
- **Main Entry Point**: `main()` function orchestrating the pipeline

### Components to be Built

1. **URL Fetcher Module**: Handles crawling and downloading Docusaurus pages
2. **Text Cleaner Module**: Extracts clean text content from HTML
3. **Chunker Module**: Segments text into appropriate chunks for embedding
4. **Embedder Module**: Integrates with Cohere API to generate embeddings
5. **Storage Module**: Manages Qdrant vector database operations
6. **Configuration Manager**: Handles environment variables and settings
7. **Main Pipeline Orchestrator**: Coordinates all modules in sequence

### Technology Stack

- **Language**: Python 3.9+
- **Package Manager**: uv (as specified)
- **HTTP Client**: requests/httpx for URL fetching
- **HTML Parser**: BeautifulSoup4 for content extraction
- **Text Processing**: nltk/regex for text cleaning
- **Embedding Provider**: Cohere API
- **Vector DB**: Qdrant Cloud (via qdrant-client)
- **Logging**: Python logging module
- **Configuration**: python-dotenv for env management

## Constitution Check

### Alignment with Project Principles

✅ **Spec-Driven Development**: Implementation follows the approved feature specification with clear requirements
✅ **AI-First Content Creation**: Leverages AI-powered embeddings for content processing
✅ **Modular and Reusable Intelligence**: Designed as modular components for reuse
✅ **Practical, Example-Driven Instruction**: Creates practical tools for developers
✅ **Accessibility and Inclusion**: Provides accessible API for documentation integration

### Compliance Status

- [x] Follows modular design principles from constitution
- [x] Implements proper error handling as required
- [x] Uses environment variables for configuration management
- [x] Maintains clear separation of concerns
- [x] Enables extensibility for future enhancements

## Gates

### Gate 1: Technical Feasibility ✓ PASSED
- All required technologies are available and compatible
- Cohere API provides embedding capabilities as needed
- Qdrant Cloud supports required operations
- Python ecosystem has necessary libraries

### Gate 2: Resource Availability ✓ PASSED
- Cohere API access available for embedding generation
- Qdrant Cloud account available for vector storage
- Required Python packages are publicly available
- No licensing conflicts with project requirements

### Gate 3: Architecture Alignment ✓ PASSED
- Design aligns with specified tech stack (Python, Cohere, Qdrant)
- Modular approach supports future extensibility
- Configuration management follows best practices
- Error handling prevents system failures

---

## Phase 0: Research & Unknown Resolution

### Research Tasks

#### R0.1: Cohere API Integration Patterns
**Decision**: Use Cohere's Python SDK for embedding generation
**Rationale**: Official SDK provides reliable, maintained interface with proper error handling
**Alternatives considered**: Direct REST API calls, other embedding providers
**Best practice**: Use official SDKs when available for stability and support

#### R0.2: Qdrant Vector Database Setup
**Decision**: Use Qdrant Cloud with collections for different document types
**Rationale**: Cloud offering provides reliability, scaling, and maintenance
**Alternatives considered**: Self-hosted Qdrant, other vector databases (Pinecone, Weaviate)
**Best practice**: Choose managed services for production-ready deployments

#### R0.3: Text Chunking Strategy
**Decision**: Implement recursive character-based chunking with overlap
**Rationale**: Preserves semantic meaning while ensuring context continuity
**Alternatives considered**: Sentence-based, paragraph-based, token-based chunking
**Best practice**: Overlapping chunks maintain context across boundaries

#### R0.4: Error Handling Approach
**Decision**: Implement graceful degradation with retry mechanisms
**Rationale**: Ensures partial success when individual URLs or API calls fail
**Alternatives considered**: Fail-fast vs graceful degradation approaches
**Best practice**: Log errors but continue processing for robustness

#### R0.5: Configuration Management
**Decision**: Use environment variables with fallback defaults
**Rationale**: Secure, flexible, and deployment-friendly approach
**Alternatives considered**: Configuration files, command-line arguments
**Best practice**: Environment variables for sensitive data and deployment flexibility

---

## Phase 1: Design Artifacts

### Data Model

#### Document Chunk Entity
- **id** (string): Unique identifier for the chunk
- **source_url** (string): Original URL where content was found
- **content** (string): Cleaned text content of the chunk
- **embedding** (vector): Numerical embedding vector from Cohere
- **metadata** (dict): Additional info (page title, headings, etc.)
- **created_at** (datetime): Timestamp of creation
- **chunk_index** (int): Position of chunk within original document

#### Embedding Vector Entity
- **vector_id** (string): Identifier for the vector in Qdrant
- **vector** (list[float]): The actual embedding values
- **collection** (string): Qdrant collection name
- **payload** (dict): Associated metadata and content

#### Processing Job Entity
- **job_id** (string): Unique identifier for the ingestion job
- **urls** (list[string]): List of URLs to process
- **status** (enum): Current status (pending, processing, completed, failed)
- **progress** (dict): Tracking metrics (processed, failed, total)
- **started_at** (datetime): Job start timestamp
- **completed_at** (datetime): Job completion timestamp

### API Contracts

#### Cohere Embedding Service Interface
```
POST /embeddings
{
  "texts": ["text1", "text2", ...],
  "model": "embed-multilingual-v2.0"  // default
}
Response:
{
  "embeddings": [[0.1, 0.2, ...], [0.3, 0.4, ...]],
  "model": "embed-multilingual-v2.0"
}
```

#### Qdrant Storage Interface
```
POST /collections/{collection}/points
{
  "points": [
    {
      "id": "unique-id",
      "vector": [0.1, 0.2, ...],
      "payload": {
        "content": "text content",
        "source_url": "original url",
        "metadata": {}
      }
    }
  ]
}
```

#### Configuration Schema
```
COHERE_API_KEY: string (required)
QDRANT_URL: string (required)
QDRANT_API_KEY: string (required)
CHUNK_SIZE: integer (default: 512)
CHUNK_OVERLAP: integer (default: 50)
MAX_RETRIES: integer (default: 3)
REQUEST_TIMEOUT: integer (default: 30)
```

### Quickstart Guide

#### Prerequisites
- Python 3.9+
- uv package manager
- Cohere API key
- Qdrant Cloud account and API key

#### Setup
1. Clone the repository
2. Navigate to the backend directory
3. Install dependencies: `uv pip install -r requirements.txt`
4. Set environment variables in `.env` file
5. Run the main pipeline: `python main.py`

#### Running the Pipeline
```bash
# Set environment variables
export COHERE_API_KEY=your_cohere_api_key
export QDRANT_URL=your_qdrant_cluster_url
export QDRANT_API_KEY=your_qdrant_api_key

# Run the ingestion pipeline
python main.py --urls https://example-docusaurus-site.com
```

---

## Phase 2: Implementation Roadmap

### Sprint 1: Foundation
- [ ] Create backend directory structure
- [ ] Initialize project with uv
- [ ] Set up configuration management
- [ ] Implement basic URL fetching module

### Sprint 2: Processing Pipeline
- [ ] Implement text cleaning and extraction
- [ ] Build chunking algorithm
- [ ] Integrate Cohere embedding service
- [ ] Connect to Qdrant vector database

### Sprint 3: Integration & Testing
- [ ] Orchestrate full pipeline in main function
- [ ] Add comprehensive error handling
- [ ] Implement logging and monitoring
- [ ] Test with sample Docusaurus sites

### Sprint 4: Optimization & Documentation
- [ ] Optimize performance for large sites
- [ ] Add configuration options
- [ ] Write comprehensive documentation
- [ ] Create test suite for pipeline components