# API Integration Guide

This guide explains how to integrate the AI Agent API with your frontend application.

## Quick Start

### 1. Start the Server

```bash
python start_server.ps1
```

Or manually:
```bash
cd AI_SLOP/API_PROVIDER
python api_server.py
```

The server will be available at `http://localhost:8000`

### 2. Test the Connection

```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "timestamp": "2025-11-15T10:30:00",
  "agent_status": "operational"
}
```

## API Endpoints

### Base URL
```
http://localhost:8000
```

### 1. Main Query Endpoint

**POST** `/query`

General-purpose endpoint that accepts natural language queries.

**Request Body:**
```json
{
  "query": "What's the weather in Syntagma tomorrow?",
  "location": "Syntagma, Athens",
  "date": "2025-11-16",
  "additional_context": {
    "user_preference": "detailed"
  }
}
```

**Response:**
```json
{
  "status": "success",
  "query": "What's the weather in Syntagma tomorrow?",
  "response": "Tomorrow in Syntagma, Athens will be partly cloudy with temperatures around 18°C. Morning temperatures will start at 14°C, reaching a high of 19°C in the afternoon...",
  "tool_calls": [
    {
      "tool": "search_weather",
      "args": {
        "location": "Syntagma, Athens",
        "date": "2025-11-16"
      },
      "result": {...},
      "timestamp": "2025-11-15T10:30:00"
    }
  ],
  "timestamp": "2025-11-15T10:30:05"
}
```

### 2. Weather Query

**POST** `/weather`

Specialized endpoint for weather queries.

**Request Body:**
```json
{
  "location": "Καλλιθέα",
  "date": "2025-11-16"
}
```

**Response:**
```json
{
  "status": "success",
  "query": "What is the weather in Καλλιθέα on 2025-11-16?",
  "response": "Weather information...",
  "tool_calls": [...],
  "timestamp": "2025-11-15T10:30:05"
}
```

### 3. Traffic Query

**POST** `/traffic`

Get traffic information, road closures, and λαϊκές.

**Request Body:**
```json
{
  "location": "Καλλιθέα",
  "date": "2025-11-15"
}
```

**Response:**
```json
{
  "status": "success",
  "query": "What is the traffic situation in Καλλιθέα on 2025-11-15? Include any road closures, construction, and λαϊκές.",
  "response": "In Καλλιθέα on Monday (Δευτέρα), there is a λαϊκή αγορά (street market) which will affect traffic and parking. The market operates from early morning until approximately 14:00...",
  "tool_calls": [
    {
      "tool": "search_traffic_info",
      "result": {
        "laikes": {
          "has_market": true,
          "day_of_week": "Δευτέρα",
          "markets": ["Καλλιθέα"]
        },
        "road_closures": [...]
      }
    }
  ],
  "timestamp": "2025-11-15T10:30:05"
}
```

### 4. Events Query

**POST** `/events`

Find events happening at a location.

**Request Body:**
```json
{
  "location": "Athens",
  "date": "2025-11-16"
}
```

### 5. Location Resolution

**POST** `/resolve-location`

Resolve location names and variations.

**Request Body:**
```json
{
  "location_query": "downtown Athens"
}
```

**Response:**
```json
{
  "status": "success",
  "response": "Downtown Athens is commonly referred to as 'Κέντρο' (Kentro) in Greek, or 'Syntagma' area. It includes Syntagma Square (Πλατεία Συντάγματος), Monastiraki, and Plaka...",
  "tool_calls": [
    {
      "tool": "resolve_location_name",
      "result": {
        "original_query": "downtown Athens",
        "resolved_name": "κέντρο",
        "alternatives": ["downtown Athens", "κέντρο", "Syntagma"],
        "confidence": "high"
      }
    }
  ]
}
```

## Frontend Integration Examples

### JavaScript/TypeScript (Fetch API)

```javascript
// Query function
async function queryAgent(userQuery, location = null, date = null) {
  const response = await fetch('http://localhost:8000/query', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      query: userQuery,
      location: location,
      date: date
    })
  });
  
  const data = await response.json();
  return data;
}

// Usage examples
// 1. Weather query
const weatherInfo = await queryAgent(
  "What's the weather like tomorrow?",
  "Syntagma, Athens",
  "2025-11-16"
);
console.log(weatherInfo.response);

// 2. Traffic query
const trafficInfo = await queryAgent(
  "Any traffic issues or λαϊκές today?",
  "Καλλιθέα"
);
console.log(trafficInfo.response);

// 3. Location not found fallback
const locationInfo = await queryAgent(
  "Where is 'Plaka'? What's happening there today?"
);
console.log(locationInfo.response);
```

### React Component Example

```jsx
import React, { useState } from 'react';

function LocationSearch() {
  const [query, setQuery] = useState('');
  const [location, setLocation] = useState('');
  const [response, setResponse] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSearch = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      const res = await fetch('http://localhost:8000/query', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: query,
          location: location || null,
          date: new Date().toISOString()
        })
      });
      
      const data = await res.json();
      setResponse(data);
    } catch (error) {
      console.error('Error:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <form onSubmit={handleSearch}>
        <input
          type="text"
          placeholder="Ask about weather, events, traffic..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
        />
        <input
          type="text"
          placeholder="Location (optional)"
          value={location}
          onChange={(e) => setLocation(e.target.value)}
        />
        <button type="submit" disabled={loading}>
          {loading ? 'Searching...' : 'Search'}
        </button>
      </form>
      
      {response && (
        <div>
          <h3>Response:</h3>
          <p>{response.response}</p>
          {response.tool_calls && (
            <details>
              <summary>Tools Used ({response.tool_calls.length})</summary>
              <ul>
                {response.tool_calls.map((tool, i) => (
                  <li key={i}>{tool.tool}</li>
                ))}
              </ul>
            </details>
          )}
        </div>
      )}
    </div>
  );
}
```

### Python Client Example

```python
import requests
from datetime import datetime, timedelta

class AgentClient:
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
    
    def query(self, query, location=None, date=None):
        """Send a query to the agent."""
        response = requests.post(
            f"{self.base_url}/query",
            json={
                "query": query,
                "location": location,
                "date": date
            }
        )
        return response.json()
    
    def get_weather(self, location, date=None):
        """Get weather for a location."""
        response = requests.post(
            f"{self.base_url}/weather",
            json={
                "location": location,
                "date": date
            }
        )
        return response.json()
    
    def get_traffic(self, location, date=None):
        """Get traffic info for a location."""
        response = requests.post(
            f"{self.base_url}/traffic",
            json={
                "location": location,
                "date": date
            }
        )
        return response.json()

# Usage
client = AgentClient()

# Weather query
weather = client.get_weather("Syntagma", datetime.now().isoformat())
print(weather['response'])

# Traffic query
traffic = client.get_traffic("Καλλιθέα")
print(traffic['response'])

# General query
result = client.query("What's happening in Plaka today?", location="Plaka")
print(result['response'])
```

## Integration Scenarios

### Scenario 1: Location Not Found by Primary APIs

When OASA API or Google Maps API don't recognize a location:

```javascript
async function handleLocationNotFound(locationQuery) {
  // Frontend detects location not found
  // Send to AI agent for resolution and information gathering
  
  const result = await fetch('http://localhost:8000/query', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      query: `I'm looking for information about ${locationQuery}. 
              Can you help me find this location and tell me about 
              weather, events, and traffic there?`,
      location: locationQuery
    })
  });
  
  const data = await result.json();
  
  // The agent will:
  // 1. Resolve the location name
  // 2. Search for weather information
  // 3. Check for events
  // 4. Look up traffic and λαϊκές
  // 5. Return comprehensive information
  
  return data.response;
}
```

### Scenario 2: Chatbot Integration

```javascript
async function processChatMessage(userMessage, chatContext) {
  // Extract location and date from context if available
  const location = chatContext.currentLocation || null;
  const date = chatContext.selectedDate || new Date().toISOString();
  
  const response = await fetch('http://localhost:8000/query', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      query: userMessage,
      location: location,
      date: date,
      additional_context: {
        conversation_id: chatContext.conversationId,
        previous_queries: chatContext.previousQueries
      }
    })
  });
  
  const data = await response.json();
  return data.response;
}
```

### Scenario 3: Search Bar Integration

```javascript
async function handleSearchBarQuery(searchText) {
  // User types in search bar
  const response = await fetch('http://localhost:8000/query', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      query: searchText
    })
  });
  
  const data = await response.json();
  
  // Display results in UI
  displayResults(data.response, data.tool_calls);
}
```

## Response Handling

### Success Response Structure

```typescript
interface QueryResponse {
  status: "success";
  query: string;
  response: string;
  tool_calls: Array<{
    tool: string;
    args: Record<string, any>;
    result: any;
    timestamp: string;
  }>;
  timestamp: string;
}
```

### Error Response Structure

```typescript
interface ErrorResponse {
  status: "error";
  query: string;
  error: string;
  tool_calls: Array<any>;
  timestamp: string;
}
```

## Best Practices

### 1. Error Handling

```javascript
async function safeQuery(query, options = {}) {
  try {
    const response = await fetch('http://localhost:8000/query', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        query,
        ...options
      }),
      timeout: 30000  // 30 second timeout
    });
    
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    
    const data = await response.json();
    
    if (data.status === 'error') {
      console.error('Agent error:', data.error);
      return {
        success: false,
        message: 'Sorry, I couldn\'t process that request.'
      };
    }
    
    return {
      success: true,
      message: data.response,
      details: data.tool_calls
    };
    
  } catch (error) {
    console.error('Request failed:', error);
    return {
      success: false,
      message: 'Unable to connect to the information service.'
    };
  }
}
```

### 2. Loading States

```javascript
function SearchComponent() {
  const [isLoading, setIsLoading] = useState(false);
  
  async function search(query) {
    setIsLoading(true);
    try {
      const result = await queryAgent(query);
      // Handle result
    } finally {
      setIsLoading(false);
    }
  }
  
  // Show loading indicator while isLoading is true
}
```

### 3. Caching

```javascript
const responseCache = new Map();

async function cachedQuery(query, location, date) {
  const cacheKey = `${query}|${location}|${date}`;
  
  if (responseCache.has(cacheKey)) {
    const cached = responseCache.get(cacheKey);
    // Check if cache is still fresh (e.g., < 5 minutes old)
    if (Date.now() - cached.timestamp < 5 * 60 * 1000) {
      return cached.data;
    }
  }
  
  const data = await queryAgent(query, location, date);
  responseCache.set(cacheKey, {
    data,
    timestamp: Date.now()
  });
  
  return data;
}
```

## CORS Configuration

For production, update the CORS settings in `api_server.py`:

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend-domain.com"],
    allow_credentials=True,
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)
```

## Rate Limiting (Recommended for Production)

Consider implementing rate limiting on the frontend:

```javascript
class RateLimiter {
  constructor(maxRequests = 10, timeWindow = 60000) {
    this.maxRequests = maxRequests;
    this.timeWindow = timeWindow;
    this.requests = [];
  }
  
  async throttle(fn) {
    const now = Date.now();
    this.requests = this.requests.filter(t => now - t < this.timeWindow);
    
    if (this.requests.length >= this.maxRequests) {
      throw new Error('Rate limit exceeded. Please wait.');
    }
    
    this.requests.push(now);
    return fn();
  }
}

const limiter = new RateLimiter(10, 60000); // 10 requests per minute

async function rateLimitedQuery(query, options) {
  return limiter.throttle(() => queryAgent(query, options));
}
```

## Testing the Integration

Use the provided `test_setup.py` script:

```bash
python test_setup.py
```

Or test individual endpoints with curl:

```bash
# Test health endpoint
curl http://localhost:8000/health

# Test query endpoint
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query": "Weather in Athens today?"}'

# Test weather endpoint
curl -X POST http://localhost:8000/weather \
  -H "Content-Type: application/json" \
  -d '{"location": "Syntagma"}'
```

## Support

For issues or questions:
1. Check the API documentation at `http://localhost:8000/docs`
2. Review the logs in the terminal where the server is running
3. Verify your `.env` file has the correct API keys
