# API_PROVIDER Module

## Quick Overview
FastAPI server that exposes REST endpoints for the AI agent, enabling frontend integration.

## How It Works
The server receives HTTP requests, validates input, calls the AI agent, and returns JSON responses.

## Key Components

### `api_server.py`
Main FastAPI application with 6 endpoints:
- **POST /query** - General-purpose natural language queries
- **POST /weather** - Specialized weather queries
- **POST /traffic** - Traffic and λαϊκές information
- **POST /events** - Events at locations
- **POST /resolve-location** - Location name resolution
- **GET /health** - Health check

## Usage

### Starting the Server
```bash
cd AI_SLOP/API_PROVIDER
python api_server.py
```

Server runs at: `http://localhost:8000`
API docs at: `http://localhost:8000/docs`

### Making Requests
```python
import requests

response = requests.post(
    "http://localhost:8000/query",
    json={"query": "Weather in Athens?"}
)
data = response.json()
```

## Request/Response Format

### Request
```json
{
  "query": "What's happening in Syntagma?",
  "location": "Syntagma",
  "date": "2025-11-15",
  "additional_context": {}
}
```

### Response
```json
{
  "status": "success",
  "query": "What's happening in Syntagma?",
  "response": "AI-generated response...",
  "tool_calls": [...],
  "timestamp": "2025-11-15T10:30:00"
}
```

## Features

- **CORS Support** - Configured for cross-origin requests
- **Auto Documentation** - Swagger UI at `/docs`
- **Error Handling** - Comprehensive error responses
- **Pydantic Validation** - Type-safe request/response models
- **Hot Reload** - Development mode with auto-restart

## Configuration

Configured via environment variables in `.env`:
```env
API_HOST=0.0.0.0
API_PORT=8000
API_RELOAD=True
```

## Integration

Designed to receive requests from:
- Chatbot interfaces
- Search bars
- Mobile apps
- Other backend services

See [API Integration Guide](../API_INTEGRATION.md) for detailed examples.

See [parent README](../README.md) for full documentation.
