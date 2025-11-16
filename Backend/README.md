# Backend API - Google Maps + OASA Integration

## 📋 Quick Overview

**Location:** `Backend/main.py`

**Purpose:** FastAPI server that combines Google Maps routing with OASA (Athens Public Transport) real-time data to provide optimized route planning.

**Port:** 8000

**Key Features:**
- Google Maps Directions API integration
- OASA real-time bus/metro/tram data
- Concurrent API requests (5-7x faster than sequential)
- Route optimization with real-time transit updates
- 24-hour route caching
- CORS-enabled for frontend integration

---

## 🏗️ Architecture

### High-Level Flow

```mermaid
graph TB
    A[Frontend Request] -->|POST /api/optimize-route| B[FastAPI Server]
    B --> C{Route Optimization}
    C --> D[Google Maps API]
    C --> E[OASA API Cache]
    
    D -->|Multiple Routes| F[Concurrent Fetch<br/>ThreadPoolExecutor]
    E -->|Real-time Data| G[OASA Enrichment]
    
    F --> H[Route Scoring]
    G --> H
    H --> I[Best Route Selection]
    I --> J[JSON Response]
    J --> A
    
    style B fill:#4CAF50
    style F fill:#2196F3
    style G fill:#FF9800
    style I fill:#9C27B0
```

### API Endpoints

```mermaid
graph LR
    A[Backend API<br/>Port 8000] --> B[/api/optimize-route<br/>POST]
    A --> C[/api/test-oasa<br/>GET]
    A --> D[/api/get-schedule/:line<br/>GET]
    A --> E[/ <br/>GET - Health]
    
    B --> F[Route Response<br/>with Steps]
    C --> G[OASA Test Data]
    D --> H[Line Schedule]
    E --> I[Server Status]
    
    style A fill:#4CAF50
    style B fill:#2196F3
    style C fill:#FF9800
    style D fill:#9C27B0
    style E fill:#607D8B
```

### Request/Response Flow

```mermaid
sequenceDiagram
    participant F as Frontend
    participant B as Backend API
    participant G as Google Maps
    participant O as OASA API
    participant C as Cache
    
    F->>B: POST /api/optimize-route
    Note over B: Parse locations
    
    par Concurrent Requests
        B->>G: Get route alternatives (offset 0)
        B->>G: Get route alternatives (offset 10)
        B->>G: Get route alternatives (offset 20)
        B->>G: Get route alternatives (offset 30)
        B->>G: Get route alternatives (offset 40)
        B->>G: Get route alternatives (offset 50)
    end
    
    G-->>B: All routes (parallel)
    
    loop For each route step
        B->>C: Check OASA cache
        alt Cache valid
            C-->>B: Cached route data
        else Cache expired
            B->>O: Fetch real-time data
            O-->>B: Live arrivals
            B->>C: Update cache
        end
    end
    
    Note over B: Score & select best route
    B->>B: Enrich with OASA real-time
    B-->>F: Optimized route with live data
```

---

## 📊 Detailed Components

### 1. Route Optimization Engine

**File:** `main.py` (Lines 607-920)

**Purpose:** Finds optimal routes combining Google Maps and OASA data

```mermaid
flowchart TD
    A[Route Request] --> B[Geocode Locations]
    B --> C[Get Transit Alternatives<br/>Concurrent]
    C --> D[Fetch 6 Routes<br/>in Parallel]
    D --> E[Score Each Route]
    
    E --> F{Scoring Factors}
    F -->|Duration| G[Base Score]
    F -->|Transfers| H[Penalty +180s each]
    F -->|Vehicle Type| I[Metro -500s<br/>Train -400s<br/>Tram -200s]
    F -->|Walking| J[Penalty if >10min]
    
    G --> K[Total Score]
    H --> K
    I --> K
    J --> K
    
    K --> L[Select Best Route]
    L --> M[Enrich with OASA]
    M --> N[Return to Client]
    
    style C fill:#2196F3
    style L fill:#4CAF50
    style M fill:#FF9800
```

**Key Functions:**
- `get_all_transit_alternatives_async()` - Concurrent Google Maps API calls
- `score_route()` - Multi-factor route evaluation
- `enrich_step_with_oasa()` - Add real-time OASA data

### 2. OASA API Integration

**File:** `main.py` (Lines 120-270)

**Purpose:** Fetch and cache Athens public transport real-time data

```mermaid
flowchart LR
    A[OASA Functions] --> B[oasa_get_routes<br/>All lines & routes]
    A --> C[oasa_get_stops_for_route<br/>Stops per line]
    A --> D[oasa_get_stop_arrivals<br/>Real-time arrivals]
    A --> E[oasa_get_closest_stops<br/>Nearby stops]
    
    B --> F[Cache<br/>24h TTL]
    C --> F
    D --> G[Live Data<br/>No cache]
    E --> G
    
    F --> H[Lookup Tables]
    H --> I[line_to_route]
    H --> J[route_to_line]
    H --> K[line_to_linecode]
    
    style F fill:#FFC107
    style G fill:#4CAF50
    style H fill:#2196F3
```

**Cache Structure:**
```python
OASA_ROUTES_CACHE = {
    'data': [],                    # All routes
    'lookup_line_to_route': {},    # Line ID → Route codes
    'lookup_route_to_line': {},    # Route code → Line ID
    'lookup_line_to_linecode': {}, # Line ID → Line code
    'last_fetched': 0,             # Timestamp
    'cache_ttl': 86400             # 24 hours
}
```

### 3. Concurrent Request System

**File:** `main.py` (Lines 607-700)

**Purpose:** Execute multiple API requests in parallel for 5-7x speed improvement

```mermaid
graph TD
    A[Start Route Search] --> B[Prepare Time Offsets<br/>0, 10, 20, 30, 40, 50 min]
    B --> C[ThreadPoolExecutor<br/>max_workers=5]
    
    C --> D[Worker 1<br/>Offset 0]
    C --> E[Worker 2<br/>Offset 10]
    C --> F[Worker 3<br/>Offset 20]
    C --> G[Worker 4<br/>Offset 30]
    C --> H[Worker 5<br/>Offset 40]
    
    D -->|2-3s| I[Google Maps API]
    E -->|2-3s| I
    F -->|2-3s| I
    G -->|2-3s| I
    H -->|2-3s| I
    
    I --> J[asyncio.gather<br/>Wait for all]
    J --> K[Process Results<br/>~3s total]
    
    K --> L[Return Routes]
    
    style C fill:#2196F3
    style J fill:#4CAF50
    style K fill:#FF9800
```

**Performance:**
- **Before:** 20 sequential requests = 10-20 seconds
- **After:** 6 concurrent requests = 2-3 seconds
- **Improvement:** 5-7x faster

### 4. Real-Time Data Enrichment

**File:** `main.py` (Lines 410-480)

**Purpose:** Add live OASA bus/metro arrival times to routes

```mermaid
sequenceDiagram
    participant R as Route Step
    participant M as Match Engine
    participant O as OASA API
    participant C as Cache
    
    R->>M: Transit step details
    Note over M: Extract line & stop
    M->>C: Find OASA stop code
    C-->>M: Stop code (Haversine distance)
    
    M->>O: Get stop arrivals
    O-->>M: Live arrival times
    
    M->>M: Match line to arrivals
    Note over M: Filter by route code
    
    M->>R: Enriched step data
    Note over R: Update instruction<br/>Add real-time info
```

**Enrichment Data:**
```json
{
  "oasa_real_time": {
    "stop_code": "12345",
    "stop_name": "Syntagma",
    "minutes_until_departure": 5,
    "actual_departure_time": "10:15",
    "vehicle_id": "7890",
    "route_code": "550",
    "all_upcoming": [
      {"minutes": "5", "vehicle": "7890"},
      {"minutes": "12", "vehicle": "7891"}
    ]
  }
}
```

---

## 🔌 API Reference

### POST /api/optimize-route

Optimize route with real-time OASA data.

**Request:**
```json
{
  "start_location": {
    "name": "Syntagma",
    "address": "Syntagma Square, Athens",
    "lat": 37.9755,
    "lng": 23.7348
  },
  "destinations": [{
    "name": "Acropolis",
    "address": "Acropolis, Athens"
  }],
  "departure_time": "2025-11-16T10:00:00",
  "mode": "transit"
}
```

**Response:**
```json
{
  "optimized_order": ["Acropolis"],
  "total_duration": 25,
  "total_distance": 1.5,
  "departure_time": "2025-11-16T10:00:00",
  "arrival_time": "2025-11-16T10:25:00",
  "overall_eta": "10:25",
  "steps": [...],
  "summary": "From Syntagma to Acropolis",
  "alternative_routes_checked": 6,
  "route_description": "M3 → Bus 230",
  "uses_real_time_oasa": true
}
```

### GET /api/test-oasa

Test OASA API connectivity and data.

**Response:**
```json
{
  "status": "✅ OASA API Working",
  "routes_count": 2500,
  "sample_route": {...},
  "stops_count": 45,
  "arrivals_count": 8
}
```

### GET /api/get-schedule/{line_name}

Get static schedule for a bus/metro line.

**Example:** `/api/get-schedule/550`

---

## 🚀 Performance

### Optimization Summary

| Metric | Before | After | Improvement |
|--------|--------|-------|-------------|
| Route calculation | 10-20s | 2-3s | **5-7x faster** |
| API calls per request | 20 | 6 | **70% fewer** |
| Concurrent requests | 1 | 5 | **5x parallel** |
| Cache hit rate | ~80% | ~95% | **Better reuse** |

### Caching Strategy

```mermaid
graph TD
    A[OASA Request] --> B{Cache Check}
    B -->|Hit < 24h old| C[Return Cached]
    B -->|Miss or Expired| D[Fetch from OASA]
    D --> E[Update Cache]
    E --> F[Build Lookup Tables]
    F --> C
    
    C --> G[Fast Response]
    
    style C fill:#4CAF50
    style D fill:#FF9800
    style F fill:#2196F3
```

---

## 🛠️ Development

### Running the Server

```bash
cd Backend
python main.py
# Or with uvicorn:
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Environment Variables

Create `.env` file:
```env
GOOGLE_MAPS_API_KEY=your_google_maps_api_key
```

### Dependencies

```bash
pip install -r requirements.txt
```

Key packages:
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `googlemaps` - Google Maps API client
- `aiohttp` - Async HTTP requests
- `pytz` - Timezone handling

---

## 🔗 Related Documentation

- [AI Agent API](./AI_SLOP/API_PROVIDER/README.md) - AI-powered queries
- [Frontend Services](../frontend/README.md) - Client integration
- [Performance Guide](../PERFORMANCE_OPTIMIZATIONS.md) - Optimization details
- [Server Architecture](../SERVER_ARCHITECTURE.md) - Full system overview

---

## 📝 Notes

- Uses Athens timezone (`Europe/Athens`) for all timestamps
- OASA cache refreshes every 24 hours
- Supports all OASA transport types (bus, metro, tram, trolleybus)
- Haversine distance calculation for accurate stop matching
- Maximum 500m radius for stop proximity
