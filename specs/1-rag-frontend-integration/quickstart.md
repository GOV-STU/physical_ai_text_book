# Quickstart: Frontend-Backend Integration with FastAPI

## Prerequisites
- Python 3.8+
- FastAPI
- Uvicorn
- OpenAI API key
- Qdrant API key and URL
- Cohere API key

## Setup
1. Install required packages: `pip install fastapi uvicorn python-dotenv`
2. Set up environment variables in `.env` file:
   ```
   OPENAI_API_KEY=your_openai_api_key
   QDRANT_URL=your_qdrant_url
   QDRANT_API_KEY=your_qdrant_api_key
   COHERE_API_KEY=your_cohere_api_key
   QDRANT_COLLECTION_NAME=document_embeddings
   ```
3. Ensure the Qdrant collection has document embeddings

## Running the API Server
1. Start the server: `uvicorn api:app --reload`
2. The API will be available at `http://localhost:8000`
3. API documentation available at `http://localhost:8000/docs`

## Example API Call
```bash
curl -X POST "http://localhost:8000/api/query" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is physical AI?",
    "top_k": 5
  }'
```

## Frontend Integration
The API returns JSON responses that can be easily consumed by any frontend framework.

## API Endpoints

### Query Endpoint
- **URL**: `/api/query`
- **Method**: POST
- **Description**: Process a user query using the RAG agent
- **Request Body**: JSON with query, session_id (optional), top_k (optional), score_threshold (optional)
- **Response**: JSON with response, source documents, and processing metadata

### Health Check Endpoint
- **URL**: `/health`
- **Method**: GET
- **Description**: Check API server health status
- **Response**: JSON with status information

## Session Management
The API supports conversation context through optional session_id parameter. Frontend can maintain conversation continuity by passing the same session_id across related queries.