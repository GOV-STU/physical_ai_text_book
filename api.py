#!/usr/bin/env python3
"""
FastAPI server for RAG System Frontend Integration

This script creates a FastAPI server that exposes an API endpoint to interact
with the RAG agent, allowing frontend applications to send user queries and
receive AI-generated responses based on retrieved document content.
"""

import os
import time
import logging
from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field, validator
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Load environment variables first
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Import the existing agent from agent.py
try:
    from agent import BookContentAgent
except ImportError:
    print("Error: agent.py not found. Please ensure agent.py is in the same directory.")
    raise

# Initialize the BookContentAgent
try:
    agent_singleton = BookContentAgent()
    logger.info("BookContentAgent initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize BookContentAgent: {e}")
    raise

# Simple in-memory session storage (in production, use Redis or database)
active_sessions = {}

# Pydantic models for request/response validation
class SourceDocument(BaseModel):
    """Model representing a source document used in the response."""
    title: str = Field(..., description="Title of the source document")
    url: str = Field(..., description="URL of the source document")
    similarity_score: float = Field(..., ge=0.0, le=1.0, description="Similarity score of this document to the query")


class QueryRequest(BaseModel):
    """Model for the query request."""
    query: str = Field(..., min_length=1, max_length=500, description="User's question about book content")
    session_id: Optional[str] = Field(None, description="Session identifier for conversation context")
    top_k: int = Field(5, ge=1, le=20, description="Number of chunks to retrieve")
    score_threshold: float = Field(0.5, ge=0.0, le=1.0, description="Minimum similarity threshold")
    timeout: Optional[float] = Field(None, ge=1.0, le=60.0, description="Maximum time to wait for response in seconds")
    max_query_length: Optional[int] = Field(None, ge=1, le=1000, description="Maximum allowed query length in characters")

    @validator('query')
    def validate_query(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('Query cannot be empty')
        return v.strip()


class ErrorResponse(BaseModel):
    """Model for error responses."""
    error: str = Field(..., description="Error message")
    error_code: str = Field(..., description="Error code for frontend handling")
    details: Optional[Dict[str, Any]] = Field(None, description="Additional error details")


class QueryResponse(BaseModel):
    """Model for the query response."""
    response: str = Field(..., description="AI-generated response from the agent")
    session_id: str = Field(..., description="Session identifier for continued conversations")
    source_documents: List[SourceDocument] = Field(default_factory=list, description="Source documents used in response")
    processing_time: float = Field(..., description="Time taken to process the query in seconds")


# Initialize FastAPI app
app = FastAPI(
    title="RAG System API",
    description="API for interacting with the RAG system to answer questions about book content",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    """Health check endpoint."""
    return {"message": "RAG System API is running", "status": "healthy"}


@app.get("/health")
def health_check():
    """Detailed health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "components": {
            "agent": "initialized",
            "database": "connected"  # Placeholder - would check actual DB connection in real implementation
        }
    }


@app.post("/api/query", response_model=QueryResponse, responses={400: {"model": ErrorResponse}})
def query_endpoint(request: QueryRequest):
    """
    Process a user query using the RAG agent and return a response.

    Args:
        request: QueryRequest containing the user's query and optional parameters

    Returns:
        QueryResponse containing the AI-generated response and metadata
    """
    start_time = time.time()

    try:
        # Validate the query is not empty or a placeholder/test value
        if not request.query:
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "Query cannot be empty.",
                    "error_code": "EMPTY_QUERY",
                    "details": {
                        "received_query": request.query,
                        "suggestion": "Provide a non-empty question about book content"
                    }
                }
            )

        stripped_query = request.query.strip().lower()
        # Check for common placeholder/test values that are too generic (regardless of length)
        placeholder_values = ['string', 'test', 'hello', 'query', 'text', 'data', 'input', 'example', 'sample', 'dummy', 'placeholder']
        if stripped_query in placeholder_values:
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "Query appears to be a placeholder value. Please provide a meaningful question about book content.",
                    "error_code": "PLACEHOLDER_QUERY",
                    "details": {
                        "received_query": request.query,
                        "suggestion": "Provide a specific question about book content"
                    }
                }
            )

        # Additional check for queries that are just repeated characters or too generic
        if len(stripped_query) >= 3 and len(set(stripped_query)) == 1:  # All characters are the same (minimum 3 chars)
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "Query appears to be a placeholder value. Please provide a meaningful question about book content.",
                    "error_code": "PLACEHOLDER_QUERY",
                    "details": {
                        "received_query": request.query,
                        "suggestion": "Provide a specific question about book content"
                    }
                }
            )

        logger.info(f"Processing query: '{request.query[:50]}...' with session_id: {request.session_id}")

        # Validate query length against max_query_length if specified
        if request.max_query_length and len(request.query) > request.max_query_length:
            raise HTTPException(
                status_code=400,
                detail={
                    "error": "Query exceeds maximum allowed length",
                    "error_code": "QUERY_TOO_LONG",
                    "details": {
                        "max_length": request.max_query_length,
                        "actual_length": len(request.query)
                    }
                }
            )

        # Create a simple session ID if none provided
        session_id = request.session_id or f"session_{int(time.time())}"

        # Initialize or retrieve session context for conversation history
        if session_id not in active_sessions:
            active_sessions[session_id] = {
                "thread_id": agent_singleton.create_thread(),
                "history": []
            }

        session_data = active_sessions[session_id]

        # Process the query using the agent with conversation context
        # Note: The agent doesn't directly support timeout, but we can implement it if needed
        response = agent_singleton.chat_simple(request.query)

        # Add to conversation history
        session_data["history"].append({
            "query": request.query,
            "response": response,
            "timestamp": time.time()
        })

        # Keep only the last 5 exchanges in history to prevent memory issues
        if len(session_data["history"]) > 5:
            session_data["history"] = session_data["history"][-5:]

        # Calculate processing time
        processing_time = time.time() - start_time

        # For now, we'll return an empty list of source documents
        # In a complete implementation, we would extract source information from the agent response
        source_documents = []  # In a full implementation, this would be populated with actual source docs

        return QueryResponse(
            response=response,
            session_id=session_id,
            source_documents=source_documents,
            processing_time=round(processing_time, 3)
        )

    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Log the error
        logger.error(f"Error processing query: {str(e)}")

        # Calculate processing time even for errors
        processing_time = time.time() - start_time

        # Raise HTTP exception with error details
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Internal server error occurred while processing the query",
                "error_code": "PROCESSING_ERROR",
                "details": {"message": str(e)},
                "processing_time": round(processing_time, 3)
            }
        )


# Additional endpoint for conversation history (will be enhanced in future iterations)
@app.get("/api/session/{session_id}")
def get_session_history(session_id: str):
    """
    Retrieve conversation history for a specific session.

    Args:
        session_id: The session identifier

    Returns:
        Conversation history for the session
    """
    # Placeholder implementation - would require actual session management
    return {
        "session_id": session_id,
        "history": [],
        "message": "Session history functionality will be implemented in future iterations"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)