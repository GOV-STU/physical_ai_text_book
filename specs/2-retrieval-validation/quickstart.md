# Quickstart Guide: RAG Retrieval Pipeline Validation

**Feature**: RAG Retrieval Pipeline Validation
**Created**: 2025-12-30

## Prerequisites

- Python 3.9 or higher
- Existing Qdrant collection with stored embeddings from Spec-1
- Cohere API key
- Environment variables configured from previous implementation
- Access to the same Qdrant instance used in Spec-1

## Setup Instructions

### 1. Verify Environment Configuration
Make sure your environment variables are set from the previous implementation:
```bash
# Verify Qdrant and Cohere configuration
env | grep -E "(QDRANT|COHERE)"
```

### 2. Navigate to Project Root
```bash
cd C:\Users\HP\Desktop\Hanzala
```

### 3. Verify Dependencies
Ensure required packages are installed (from previous implementation):
```bash
pip list | grep -E "(qdrant|cohere|python-dotenv)"
```

## Running the Validation

### Basic Retrieval Validation
```bash
# Run with a simple test query
python retrieve.py --query "What is physical AI?" --top-k 5

# Run with different query and result count
python retrieve.py --query "ROS2 introduction" --top-k 3

# Run with detailed output
python retrieve.py --query "simulation in robotics" --top-k 5 --verbose
```

### Batch Validation Testing
```bash
# Run comprehensive batch validation
python retrieve.py --batch-test

# Run validation with specific test queries
python retrieve.py --test-file validation_queries.txt

# Run validation with custom validation parameters
python retrieve.py --query "AI and robotics" --top-k 5 --threshold 0.6 --timeout 30
```

### Validation Options
```bash
# Available command-line options:
--query TEXT          Single query to test retrieval
--top-k INTEGER      Number of results to retrieve (default: 5)
--threshold FLOAT    Minimum similarity score threshold (default: 0.5)
--timeout INTEGER    Query timeout in seconds (default: 30)
--verbose            Show detailed output and validation steps
--batch-test         Run comprehensive batch validation
--test-file PATH     File with multiple test queries
--collection TEXT    Qdrant collection name (default: document_embeddings)
--validate-only      Run only validation on existing results
```

## Expected Output

When running the validation, you should see:

1. **Connection Status**: Confirmation of Qdrant connection
2. **Query Processing**: Query vectorization and search execution
3. **Retrieved Results**: Top-k chunks with similarity scores
4. **Content Validation**: Source URL and metadata verification
5. **Performance Metrics**: Response times and system performance
6. **Validation Summary**: Overall validation results

Example output:
```
Connection to Qdrant: SUCCESS
Query: "What is physical AI?"
Query embedding generated in: 0.234s
Search completed in: 0.120s

Retrieved 5 chunks:
1. [0.85] "Physical AI combines artificial intelligence..." (source: https://.../what-is-physical-ai)
2. [0.78] "Physical AI systems integrate..." (source: https://.../foundations/ai-meets-physical-world)
...

Validation Results:
- Source URL matching: 100% (5/5 matches)
- Metadata accuracy: 0.95
- Content relevance: 0.89
- Overall score: 0.94
- Validation passed: TRUE
```

## Validation Criteria

The validation is considered successful if:
- Qdrant connection is established (100% success rate)
- Retrieved content matches source URLs and metadata (≥95% accuracy)
- Top-k results are relevant to the query (≥85% relevance)
- Query operations complete within 5 seconds
- No errors during end-to-end execution

## Troubleshooting

### Common Issues

1. **Connection Errors**: Verify QDRANT_URL and QDRANT_API_KEY environment variables
2. **Query Embedding Failures**: Check COHERE_API_KEY configuration
3. **Empty Results**: Verify that the collection contains vectors from Spec-1
4. **Performance Issues**: Check network connectivity and Qdrant instance performance

### Verification Steps

1. Check that the Qdrant collection exists and has vectors:
   ```python
   # In Python console
   from qdrant_client import QdrantClient
   client = QdrantClient(url=os.getenv('QDRANT_URL'), api_key=os.getenv('QDRANT_API_KEY'))
   collection_info = client.get_collection("document_embeddings")
   print(f"Points in collection: {collection_info.points_count}")
   ```

2. Verify environment variables:
   ```bash
   echo $QDRANT_URL
   echo $QDRANT_API_KEY
   echo $COHERE_API_KEY
   ```

## Next Steps

1. **Run comprehensive validation** with various query types
2. **Test edge cases** with unusual queries or queries with no good matches
3. **Monitor performance** under different load conditions
4. **Validate accuracy** against expected results from the textbook content