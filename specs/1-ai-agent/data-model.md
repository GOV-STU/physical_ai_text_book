# Data Model: AI Agent with Retrieval-Augmented Capabilities

## Entities

### QueryRequest
- **query_text**: string (user's natural language question about book content)
- **top_k**: integer (number of chunks to retrieve, optional, default: 5)
- **score_threshold**: float (minimum similarity threshold, optional, default: 0.5)
- **conversation_id**: string (optional, for context management in extended conversations)

### RetrievedChunks
- **chunks**: array of Chunk objects (retrieved document segments)
- **total_chunks_found**: integer (total number of relevant chunks found)
- **search_time_ms**: float (time taken for the search operation)
- **query_embedding_time_ms**: float (time taken to generate query embeddings)

### Chunk
- **id**: string (Qdrant document ID for the chunk)
- **content**: string (text content of the retrieved chunk)
- **source_url**: string (URL of the source document where the chunk originated)
- **similarity_score**: float (similarity score between query and chunk, 0.0-1.0)
- **document_title**: string (title of the source document)
- **chunk_index**: integer (position of this chunk within the source document)
- **total_chunks**: integer (total number of chunks in the source document)
- **metadata**: object (additional document metadata including headings, word count, etc.)
- **word_count**: integer (number of words in the chunk)

### AgentResponse
- **response_text**: string (AI-generated response based on retrieved content)
- **retrieved_chunks_used**: array of Chunk objects (chunks that influenced the response)
- **confidence_level**: float (confidence in response accuracy based on retrieval quality)
- **conversation_context**: object (context preserved for follow-up queries)
- **processing_time_ms**: float (total time taken to generate the response)

### AgentToolResponse
- **status**: string ("success" or "no_results" or "error")
- **chunks**: array of Chunk objects (retrieved content when successful)
- **message**: string (descriptive message when no results or error)
- **source_count**: integer (number of unique sources in results)

## Relationships

- **QueryRequest** → **RetrievedChunks**: One query produces one set of retrieved chunks
- **RetrievedChunks** contains multiple **Chunk** objects
- **AgentResponse** references **RetrievedChunks** that influenced the response
- **AgentToolResponse** wraps the **RetrievedChunks** for OpenAI tool interface

## Validation Rules

### QueryRequest Validation
- query_text must be non-empty string
- query_text must be between 5 and 500 characters
- top_k must be between 1 and 20
- score_threshold must be between 0.0 and 1.0

### Chunk Validation
- content must be non-empty string
- similarity_score must be between 0.0 and 1.0
- source_url must be a valid URL format
- document_title must be non-empty string

### AgentResponse Validation
- response_text must be non-empty string
- response_text must be based only on content from referenced chunks
- confidence_level must be between 0.0 and 1.0

## State Transitions

### Query Processing Flow
1. **QueryReceived**: QueryRequest created with user input
2. **RetrievalInProgress**: Query embedding generated and search initiated
3. **RetrievalComplete**: RetrievedChunks created with search results
4. **ResponseGeneration**: AgentResponse created using retrieved chunks
5. **ResponseDelivered**: AgentResponse sent to user

### Error States
- **EmbeddingFailed**: QueryProcessor fails to generate embedding
- **SearchFailed**: Qdrant connection or search operation fails
- **NoResults**: Search returns no relevant chunks
- **ResponseFailed**: Agent fails to generate response