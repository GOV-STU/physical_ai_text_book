# Data Model: Frontend-Backend Integration with FastAPI

## Entities

### QueryRequest
- **query**: string (user's question about book content)
- **session_id**: string (optional, for conversation context management)
- **top_k**: integer (number of chunks to retrieve, optional, default: 5)
- **score_threshold**: float (minimum similarity threshold, optional, default: 0.5)

### QueryResponse
- **response**: string (AI-generated response from the agent)
- **session_id**: string (session identifier for continued conversations)
- **source_documents**: array of SourceDocument objects (sources used in response)
- **processing_time**: float (time taken to process the query in seconds)

### SourceDocument
- **title**: string (title of the source document)
- **url**: string (URL of the source document)
- **similarity_score**: float (similarity score of this document to the query)

### ErrorResponse
- **error**: string (error message)
- **error_code**: string (error code for frontend handling)
- **details**: object (additional error details, optional)

## Relationships

- **QueryRequest** → **QueryResponse**: One request produces one response
- **QueryResponse** contains multiple **SourceDocument** objects
- **ErrorResponse** provides alternative to **QueryResponse** for failed requests

## Validation Rules

### QueryRequest Validation
- query must be non-empty string
- query must be between 5 and 500 characters
- top_k must be between 1 and 20
- score_threshold must be between 0.0 and 1.0
- session_id must be a valid identifier format if provided

### QueryResponse Validation
- response must be non-empty string
- session_id must match the input session_id or be newly generated
- source_documents must have valid titles and URLs
- processing_time must be a positive number

### SourceDocument Validation
- title must be non-empty string
- url must be a valid URL format
- similarity_score must be between 0.0 and 1.0

### ErrorResponse Validation
- error must be non-empty string
- error_code must be a valid error code format
- details must be a valid object if present

## State Transitions

### Query Processing Flow
1. **RequestReceived**: QueryRequest created with user input
2. **Processing**: Agent processes the query with retrieval
3. **ResponseGenerated**: QueryResponse created with agent response
4. **ResponseDelivered**: QueryResponse sent to frontend

### Error States
- **InvalidInput**: QueryRequest validation fails
- **AgentError**: Agent processing fails
- **Timeout**: Request processing exceeds time limits
- **ServiceUnavailable**: Backend services are unavailable