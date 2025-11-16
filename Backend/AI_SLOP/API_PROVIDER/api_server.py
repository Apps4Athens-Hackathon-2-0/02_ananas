"""
FastAPI provider for the AI agent.
This module exposes endpoints to receive requests from the frontend.
"""
from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any
from datetime import datetime
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from AGENT.agent import create_agent

# Initialize FastAPI app
app = FastAPI(
    title="Location Information AI Agent API",
    description="AI-powered agent for gathering location, weather, events, and traffic information",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this based on your frontend URL in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the AI agent
agent = create_agent()


# Request/Response Models
class QueryRequest(BaseModel):
    """Request model for information queries."""
    query: str = Field(..., description="The user's query text", min_length=1)
    location: Optional[str] = Field(None, description="Optional location context")
    date: Optional[str] = Field(None, description="Optional date in ISO format")
    additional_context: Optional[Dict[str, Any]] = Field(None, description="Any additional context")

    class Config:
        json_schema_extra = {
            "example": {
                "query": "What's the weather like in Syntagma tomorrow?",
                "location": "Syntagma, Athens",
                "date": "2025-11-16"
            }
        }


class QueryResponse(BaseModel):
    """Response model for information queries."""
    status: str = Field(..., description="Status of the query (success/error)")
    query: str = Field(..., description="The original query")
    response: str = Field(..., description="The AI agent's response")
    tool_calls: list = Field(default=[], description="List of tools that were called")
    timestamp: str = Field(..., description="Timestamp of the response")
    error: Optional[str] = Field(None, description="Error message if status is error")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    timestamp: str
    agent_status: str


# Endpoints
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint."""
    return {
        "message": "Location Information AI Agent API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Health check endpoint.
    
    Returns the status of the API and the AI agent.
    """
    try:
        # Simple check to see if agent is initialized
        agent_status = "operational" if agent else "unavailable"
    except Exception:
        agent_status = "error"
    
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "agent_status": agent_status
    }


@app.post("/query", response_model=QueryResponse, tags=["Query"])
async def process_query(request: QueryRequest):
    """
    Process a user query and return comprehensive information.
    
    This endpoint receives text input from the frontend (chatbot or search bar),
    processes it with the AI agent, and returns structured information.
    
    The agent will:
    - Search for weather information if relevant
    - Find events at the location
    - Check traffic conditions, road closures, and λαϊκές
    - Resolve location names
    - Use fallback deep searches when needed
    
    Args:
        request: QueryRequest with user query and optional context
        
    Returns:
        QueryResponse with results and information gathered
    """
    try:
        # Build context from request
        context = {}
        if request.location:
            context["location"] = request.location
        if request.date:
            context["date"] = request.date
        if request.additional_context:
            context.update(request.additional_context)
        
        # Process the query with the agent
        result = agent.process_query(request.query, context if context else None)
        
        return QueryResponse(**result)
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing query: {str(e)}"
        )


@app.post("/weather", tags=["Specialized Queries"])
async def get_weather(
    location: str = Body(..., embed=True),
    date: Optional[str] = Body(None, embed=True)
):
    """
    Specialized endpoint for weather queries.
    
    Args:
        location: Location to get weather for
        date: Optional date in ISO format
        
    Returns:
        Weather information
    """
    query = f"What is the weather in {location}"
    if date:
        query += f" on {date}"
    query += "?"
    
    return await process_query(QueryRequest(
        query=query,
        location=location,
        date=date
    ))


@app.post("/traffic", tags=["Specialized Queries"])
async def get_traffic(
    location: str = Body(..., embed=True),
    date: Optional[str] = Body(None, embed=True)
):
    """
    Specialized endpoint for traffic queries.
    
    Args:
        location: Location to get traffic info for
        date: Optional date in ISO format
        
    Returns:
        Traffic information including closures and λαϊκές
    """
    query = f"What is the traffic situation in {location}"
    if date:
        query += f" on {date}"
    query += "? Include any road closures, construction, and λαϊκές."
    
    return await process_query(QueryRequest(
        query=query,
        location=location,
        date=date
    ))


@app.post("/events", tags=["Specialized Queries"])
async def get_events(
    location: str = Body(..., embed=True),
    date: Optional[str] = Body(None, embed=True)
):
    """
    Specialized endpoint for events queries.
    
    Args:
        location: Location to search events for
        date: Optional date in ISO format
        
    Returns:
        Events information
    """
    query = f"What events are happening in {location}"
    if date:
        query += f" on {date}"
    query += "?"
    
    return await process_query(QueryRequest(
        query=query,
        location=location,
        date=date
    ))


@app.post("/resolve-location", tags=["Specialized Queries"])
async def resolve_location(
    location_query: str = Body(..., embed=True)
):
    """
    Resolve a location name or query.
    
    Args:
        location_query: The location query to resolve
        
    Returns:
        Resolved location information
    """
    query = f"What is the exact location for '{location_query}'? Help me understand different ways this location might be named."
    
    return await process_query(QueryRequest(
        query=query,
        location=location_query
    ))


# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    """Handle 404 errors."""
    return {
        "status": "error",
        "message": "Endpoint not found",
        "timestamp": datetime.now().isoformat()
    }


@app.exception_handler(500)
async def internal_error_handler(request, exc):
    """Handle 500 errors."""
    return {
        "status": "error",
        "message": "Internal server error",
        "timestamp": datetime.now().isoformat()
    }


if __name__ == "__main__":
    import uvicorn
    
    # Run the FastAPI app on port 8001 (Backend API uses 8000)
    uvicorn.run(
        "api_server:app",
        host="0.0.0.0",
        port=8001,
        reload=True,
        log_level="info"
    )
