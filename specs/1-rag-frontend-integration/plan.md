# Implementation Plan: Frontend-Backend Integration with FastAPI

**Feature**: 1-rag-frontend-integration
**Created**: 2025-12-31
**Status**: Draft
**Author**: Claude Code

## Technical Context

This plan outlines the implementation of a FastAPI server to integrate the backend RAG system with a frontend. The server will expose a query endpoint that calls the existing agent from agent.py and returns responses to the frontend in JSON format.

### Current Architecture
- **RAG Agent**: `agent.py` contains the BookContentAgent using OpenAI Agents SDK
- **Retrieval Logic**: `retrieve.py` contains the retrieval validation logic
- **Frontend**: Docusaurus-based documentation site (implied from spec)
- **API Server**: New FastAPI server to be created as `api.py`

### Key Components to Implement
- **FastAPI Server**: Single `api.py` file implementing the server
- **Query Endpoint**: HTTP endpoint that accepts queries and returns agent responses
- **Agent Integration**: Call existing agent functionality from `agent.py`
- **JSON Response Format**: Structured responses for frontend consumption
- **Error Handling**: Proper error responses for frontend integration

### Dependencies
- FastAPI
- Pydantic
- Uvicorn (for running the server)
- Python 3.8+
- Existing `agent.py` and `retrieve.py` modules
- Environment variables for API keys

## Constitution Check

### Alignment with Project Principles

✅ **Spec-Driven Development**: Implementation follows the defined specification with clear acceptance criteria
✅ **AI-First Content Creation**: Leverages AI tools for content interaction and retrieval
✅ **Modular and Reusable Intelligence**: API design allows for reusable components
✅ **Practical, Example-Driven Instruction**: Implementation provides practical API example
✅ **Accessibility and Inclusion**: API interface accessible to various frontend implementations

### Compliance Verification
- Implementation will follow the spec-defined acceptance criteria
- Code will be modular and reusable
- Implementation will include proper error handling and documentation

## Gates

### Gate 1: Architecture Alignment
- [X] Implementation aligns with existing architecture
- [X] Uses existing agent functionality as specified
- [X] Maintains compatibility with current tech stack

### Gate 2: Technical Feasibility
- [X] All required dependencies are available
- [X] FastAPI integration with existing agent is feasible
- [X] JSON-based communication is compatible with frontend requirements

### Gate 3: Quality Standards
- [X] Implementation will meet project quality standards
- [X] Will include proper error handling and validation
- [X] Code will be maintainable and well-documented

## Phase 0: Outline & Research

### Research Tasks

1. **FastAPI Integration with Existing Agent**
   - Decision: Wrap existing BookContentAgent in FastAPI endpoints
   - Rationale: Reuses existing validated agent logic while providing web API interface
   - Alternatives considered: Complete rewrite vs. wrapper around existing agent vs. separate service

2. **Request/Response Format Design**
   - Decision: Use Pydantic models for request/response validation
   - Rationale: Provides type safety and automatic validation for API endpoints
   - Alternatives considered: Plain dictionaries vs. Pydantic models vs. custom validation

3. **Session/Conversation Management**
   - Decision: Implement optional session ID in requests to maintain conversation context
   - Rationale: Supports multi-turn conversations as required by specifications
   - Alternatives considered: Server-side session storage vs. client-managed context

### Technical Unknowns Resolved
- FastAPI compatibility with existing agent: Confirmed through research
- Conversation context management: Handled through session IDs in requests
- JSON serialization of agent responses: Handled by Pydantic models

## Phase 1: Design & Contracts

### Data Model: data-model.md

```markdown
# Data Model: Frontend-Backend Integration with FastAPI

## Entities

### QueryRequest
- query: string (user's question about book content)
- session_id: string (optional, for conversation context management)
- top_k: integer (number of chunks to retrieve, optional, default: 5)
- score_threshold: float (minimum similarity threshold, optional, default: 0.5)

### QueryResponse
- response: string (AI-generated response from the agent)
- session_id: string (session identifier for continued conversations)
- source_documents: array of SourceDocument objects (sources used in response)
- processing_time: float (time taken to process the query in seconds)

### SourceDocument
- title: string (title of the source document)
- url: string (URL of the source document)
- similarity_score: float (similarity score of this document to the query)

### ErrorResponse
- error: string (error message)
- error_code: string (error code for frontend handling)
- details: object (additional error details, optional)
```

### API Contracts

#### Query Endpoint Contract
```
POST /api/query
Description: Process a user query using the RAG agent

Request Body (application/json):
{
  "query": "What is physical AI?",
  "session_id": "session-123", (optional)
  "top_k": 5, (optional)
  "score_threshold": 0.5 (optional)
}

Response (application/json):
Success (200):
{
  "response": "Physical AI refers to the integration of artificial intelligence...",
  "session_id": "session-123",
  "source_documents": [
    {
      "title": "Physical AI Principles",
      "url": "https://example.com/physical-ai",
      "similarity_score": 0.89
    }
  ],
  "processing_time": 2.45
}

Error (400, 422, 500):
{
  "error": "Invalid query parameters",
  "error_code": "INVALID_INPUT",
  "details": {
    "query": "Query cannot be empty"
  }
}
```

### Quickstart Guide: quickstart.md

```markdown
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
```

## Phase 2: Implementation Plan

### Implementation Steps

1. **Create API Core (`api.py`)**
   - Initialize FastAPI app
   - Define Pydantic models for request/response validation
   - Set up dependency injection for the agent

2. **Integrate Agent Functionality**
   - Create endpoint that instantiates and uses BookContentAgent
   - Handle conversation context management
   - Format agent responses for JSON serialization

3. **Implement Request/Response Handling**
   - Validate incoming requests using Pydantic models
   - Format responses according to API contract
   - Handle errors gracefully with appropriate status codes

4. **Add Error Handling and Validation**
   - Implement input validation for all parameters
   - Handle agent errors and timeouts
   - Provide meaningful error messages to frontend

5. **Testing and Documentation**
   - Test single queries and conversation context
   - Verify error handling and edge cases
   - Generate API documentation with Swagger UI

### File Structure
```
project-root/
├── api.py (FastAPI server implementation)
├── agent.py (existing RAG agent - reused)
├── retrieve.py (existing retrieval logic - reused)
├── .env (environment variables)
└── requirements.txt (dependencies)
```

## Risk Analysis

### Top 3 Risks

1. **Session Management Complexity**
   - Risk: Maintaining conversation context across HTTP requests could be complex
   - Mitigation: Use optional session IDs that the frontend can manage

2. **Response Time Performance**
   - Risk: Agent responses may take too long, causing poor user experience
   - Mitigation: Implement proper timeout handling and async processing where possible

3. **Error Handling in Production**
   - Risk: Agent or retrieval failures could crash the API server
   - Mitigation: Comprehensive error handling with graceful degradation

## Evaluation Criteria

### Definition of Done
- [ ] FastAPI server exposes a query endpoint as specified
- [ ] Endpoint accepts JSON requests and returns JSON responses
- [ ] Server integrates with existing agent from agent.py
- [ ] Responses include proper source attribution
- [ ] Error handling is implemented for all failure scenarios
- [ ] API documentation is available via Swagger UI
- [ ] Implementation follows all specified requirements (FR-001 through FR-008)
- [ ] Code is well-documented and maintainable

### Output Validation
- [ ] Format: Single `api.py` file at project root
- [ ] Requirements: Uses FastAPI and integrates with existing agent
- [ ] Safety: Proper error handling and input validation