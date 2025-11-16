Hackathon Dim 2025-2026 Athens

# Team Members and contributors for the project

GitHub names:

* EinShadow
    * (AthanasiosDimou)
* Vasileios Manolakas
    * (VasilisManolakas)
* Λ T L Λ N T I S 
    * (drnikos)
* PaulosK
    * (PaulosKapa)

---

# App Concept

---

<div align="center">
    <h1>Team ananas</h1>
</div>

---

<div align="center">
    <body>
        <img src="../assetsananas.jpg" alt="Ananas" width="100%" height="100%">
    </body>
</div>

---




# Abstract

This file is to documentate the process and steps we took for the app we will create. Also here will be documentation referances and other useful information about the app.

# Introduction

This Hackathon is about AI and thus such should most likely be the project about. The app we choose is a type of upgrade for the google maps and generally the map and tylematic apps that exist today in Athens. In 2025-2026 Athens has more less a problem with traffic and pollution. The idea is to create an app that will help people find the best routes to their destinations while also taking into account the environmental impact of their choices. The app will use AI to analyze traffic patterns, pollution levels, and other factors to provide users with the most efficient and eco-friendly routes. Population and times of the day that is best to commute but also turist plans and special routes for them via AI will be available.


# The Concept

```mermaid

flowchart TD

subgraph Frontend

    Animation?
    Map
    Buttons
    r[retractable components]
    seethrough[see-through components on top of the map to look cool?]
    API_receiver

end

subgraph Backend

    DB[DataBase]
    API_data_sender
    API_FOR_PCB
    API_FOR_MAPS
    AI_Module
    weather[Weather API]
    web_crawler
    web_scraper

end

subgraph PCB

    RC522[RC522 RFID Reader]
    Microcontroller
    PowerSupply

end

PCB("ESP32?") --> RC522 


Frontend <-- API --> Backend <-- API if we have time --> PCB

```

# App Structure

```md

._|
  |-- Frontend
      |-- src
          |-- components
              |-- Map (MapView, MarkerCluster, RouteOverlay)
              |-- RouteList (RouteCard, RouteDetails, Filters)
              |-- Search (SearchBar, Autocomplete, RecentSearches)
              |-- Navigation (Navbar, Sidebar, BottomSheet)
              |-- AI (ChatInterface, VoiceControl, Suggestions)
              |-- User (Profile, Preferences, History)
              |-- Common (Button, Input, Modal, Toast)
          |-- pages
              |-- Home
              |-- RouteSearch
              |-- LiveTracking
              |-- RouteDetails
              |-- TouristRoutes
              |-- Profile
              |-- Settings
          |-- services
              |-- api (axios/fetch configurations)
              |-- auth (authentication logic)
              |-- location (geolocation handling)
              |-- storage (localStorage/IndexedDB)
          |-- hooks
              |-- useGeolocation.ts
              |-- useDebounce.ts
              |-- useWebSocket.ts
          |-- store (Redux/Zustand/Context)
              |-- userSlice
              |-- routeSlice
              |-- mapSlice
          |-- styles
              |-- globals.css
              |-- variables.css
              |-- themes
          |-- utils
              |-- helpers.ts
              |-- constants.ts
              |-- validators.ts
              |-- formatters.ts
          |-- types
              |-- Route.ts
              |-- User.ts
              |-- Location.ts

  |-- Backend
      |-- src
          |-- controllers
              |-- routeController.ts/py
              |-- userController.ts/py
              |-- aiController.ts/py
              |-- oasaController.ts/py
          |-- models
              |-- User
              |-- Route
              |-- Stop
              |-- Vehicle
              |-- Preference
          |-- routes
              |-- api.ts/py
              |-- auth.ts/py
              |-- websocket.ts/py
          |-- services
              |-- oasaService (OASA API integration)
              |-- mapService (Google Maps/Leaflet)
              |-- aiService (LLM integration)
              |-- cacheService (Redis)
              |-- analyticsService
              |-- predictionService (ML models)
          |-- middlewares
              |-- auth.ts/py
              |-- validation.ts/py
              |-- rateLimit.ts/py
              |-- errorHandler.ts/py
              |-- logger.ts/py
          |-- utils
              |-- database.ts/py
              |-- helpers.ts/py
              |-- constants.ts/py
          |-- config
              |-- database.ts/py
              |-- env.ts/py
              |-- cors.ts/py
          |-- jobs (Background tasks)
              |-- updateTransitData
              |-- trafficAnalysis
              |-- modelTraining

  |-- AI_Module
      |-- models
          |-- route_predictor.py
          |-- crowding_model.py
          |-- pollution_estimator.py
      |-- data
          |-- training_data
          |-- preprocessed
      |-- notebooks (Jupyter for experiments)
      |-- inference
          |-- api.py
          |-- utils.py

  |-- Assets
      |-- images
          |-- logos
          |-- icons
          |-- markers
      |-- fonts
      |-- animations
      |-- sounds (for notifications)

  |-- Database
      |-- migrations
      |-- seeds
      |-- schemas

  |-- Tests
      |-- unit
      |-- integration
      |-- e2e

  |-- Docs
      |-- API.md
      |-- SETUP.md
      |-- CONTRIBUTING.md
      |-- ARCHITECTURE.md

```

# Features

Those normal google maps has:
- Route Planning
- Real-time Traffic Updates (will improve it with OASA API for Athens)
- Public Transit Information
- Points of Interest (POI)
- GPS Tracking
- Voice Navigation
- Offline Maps

Map though, we might need it from leaflet (you do not have map of your own from google map api or from seraapi, also you do not have time to make your maps cause the hackathon will require us to beuild the app in something less than 2 days) and from seraapi to ensure the data is correct and updated.

Additional Features with AI:
- special routes for tourists (multiple point routes just for tourism)
- Question Answering about routes, places, public transport etc.
- Eco-friendly route suggestions
- time suggestions for travel
- Personalized Recommendations based on user preferences and history (or maybe google calendar, later on if we connect it as well later on)
- Predictive Analysis for traffic and delays
- Integration with Weather Data for route adjustments
- questions about the algorithm and why it choose that route or what to do in specific cases in the road (voice activated for road safety)
- **Carbon footprint calculator** showing environmental impact of route choices
- **Crowding predictions** using ML to predict bus/metro occupancy
- **Accessibility routing** for wheelchair users and mobility-impaired travelers
- **Multi-modal optimization** combining walk + bus + metro + bike
- **Price comparison** for different route options
- **Real-time incident detection** using social media and user reports
- **Voice assistant integration** for hands-free navigation
- **Offline mode** with cached routes and maps
- **Social features** - share routes, rate routes, community tips
- **Gamification** - rewards for eco-friendly choices, streak tracking

for the data handling I was thinking a data aquire per day next per week once you reach it that is, then a month and then yearly. This way can use probability algorithms to predict traffic and other things. Also we can use web scraping and web crawling to get more data about events in the city that might affect traffic and routes.

The amount of updating the data is increased cause, at the start is small as the app just start and you will not have any data for prediction via bayesian networks or other algorithms, but as time passes the data increases and thus the predictions and analysis get better.

just like google you could use borrel ford or hertz or dijkstra algorithms to find the best route where the weights can be based on the traffic, like in google maps. 

---

# Development Setup Guide

## Prerequisites

### Required Software
```bash
# Node.js and pnpm (Frontend)
- Node.js 18+ or 20+ (LTS recommended)
- pnpm (Fast, disk space efficient package manager)

# Python (Backend)
- Python 3.10+ or 3.11+ recommended
- pip (Python package manager)
- virtualenv or venv

# Database
- PostgreSQL 15+ with PostGIS extension
- Redis (for caching)

# Optional
- Docker & Docker Compose (for containerization)
- Git (version control)
```

### Installation Commands (Windows)

```powershell
# Install Node.js from https://nodejs.org/
# After Node.js installation, install pnpm
npm install -g pnpm

# Verify installations
node --version
pnpm --version

# Install Python from https://python.org/
python --version
pip --version

# Install PostgreSQL from https://www.postgresql.org/download/windows/
# Install Redis from https://github.com/microsoftarchive/redis/releases
```

---

## Backend Setup (Python + FastAPI + Uvicorn)

### Port Configuration: **8000**

### 1. Create Backend Directory Structure

```powershell
# Navigate to project root
cd C:\Users\nasso\Downloads\HackathonDim2025

# Create backend directory
mkdir backend
cd backend

# Create Python virtual environment
python -m venv venv

# Activate virtual environment (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# If you get execution policy error, run:
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

### 2. Install Backend Dependencies

```powershell
# Install core dependencies
pip install fastapi uvicorn[standard]
pip install sqlalchemy psycopg2-binary alembic
pip install pydantic pydantic-settings
pip install python-jose[cryptography] passlib[bcrypt]
pip install python-multipart
pip install redis
pip install httpx requests

# AI/ML libraries
pip install langchain langchain-openai langchain-community
pip install ollama chromadb
pip install pandas numpy scikit-learn

# Geospatial
pip install geopy

# Environment management
pip install python-dotenv

# WebSocket support
pip install python-socketio

# CORS middleware
pip install fastapi-cors

# Save dependencies
pip freeze > requirements.txt
```

### 3. Create Backend Files

**backend/main.py** - Main application file
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(
    title="Athens Transit API",
    description="Eco-friendly route planning for Athens",
    version="1.0.0"
)

# CORS configuration for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def root():
    return {
        "message": "Athens Transit API",
        "status": "running",
        "docs": "http://localhost:8000/docs"
    }

@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}

# Import routers here
# from routes import routes, users, ai
# app.include_router(routes.router, prefix="/api/routes", tags=["routes"])
# app.include_router(users.router, prefix="/api/users", tags=["users"])
# app.include_router(ai.router, prefix="/api/ai", tags=["ai"])

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,  # Auto-reload on code changes
        log_level="info"
    )
```

**backend/.env** - Environment variables
```env
# Database
DATABASE_URL=postgresql://username:password@localhost:5432/athens_transit
POSTGRES_USER=postgres
POSTGRES_PASSWORD=yourpassword
POSTGRES_DB=athens_transit

# Redis
REDIS_URL=redis://localhost:6379

# JWT
SECRET_KEY=your-super-secret-key-change-this-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# OASA API
OASA_API_BASE_URL=https://telematics.oasa.gr/api

# AI Configuration
OLLAMA_BASE_URL=http://localhost:11434
OPENAI_API_KEY=your-openai-key-if-using

# Google Maps (optional)
GOOGLE_MAPS_API_KEY=your-google-maps-key

# Weather API
WEATHER_API_KEY=your-weather-api-key

# Environment
ENVIRONMENT=development
```

**backend/config.py** - Configuration management
```python
from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    # API Settings
    app_name: str = "Athens Transit API"
    debug: bool = True
    
    # Database
    database_url: str
    
    # Redis
    redis_url: str = "redis://localhost:6379"
    
    # Security
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    
    # External APIs
    oasa_api_base_url: str
    google_maps_api_key: str = ""
    weather_api_key: str = ""
    
    # AI
    ollama_base_url: str = "http://localhost:11434"
    openai_api_key: str = ""
    
    class Config:
        env_file = ".env"

@lru_cache()
def get_settings():
    return Settings()
```

### 4. Run Backend Server

```powershell
# Make sure you're in backend directory with venv activated
cd backend
.\venv\Scripts\Activate.ps1

# Run with Uvicorn
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

# Or run Python file directly (if main block is present)
python main.py
```

**Expected Output:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using WatchFiles
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

**Access API Documentation:**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## Frontend Setup (React + TypeScript + Vite + pnpm)

### Port Configuration: **3000**

### 1. Create Frontend Project

```powershell
# Navigate to project root
cd C:\Users\nasso\Downloads\HackathonDim2025

# Create React + TypeScript project with Vite
pnpm create vite frontend --template react-ts

# Navigate to frontend
cd frontend

# Install dependencies
pnpm install
```

### 2. Install Frontend Dependencies

```powershell
# Core dependencies
pnpm add react-router-dom
pnpm add axios
pnpm add @tanstack/react-query

# UI Libraries
pnpm add leaflet react-leaflet
pnpm add @types/leaflet -D
pnpm add tailwindcss postcss autoprefixer -D
pnpm add clsx tailwind-merge

# State Management (choose one)
pnpm add zustand
# OR
pnpm add @reduxjs/toolkit react-redux

# Form handling
pnpm add react-hook-form zod @hookform/resolvers

# Real-time
pnpm add socket.io-client

# Date handling
pnpm add date-fns

# Icons
pnpm add lucide-react
# OR
pnpm add react-icons

# Animations
pnpm add framer-motion

# Optional: UI Component Library
pnpm add @radix-ui/react-dialog @radix-ui/react-dropdown-menu
# OR
pnpm add @mui/material @emotion/react @emotion/styled
```

### 3. Configure Tailwind CSS

```powershell
# Initialize Tailwind
npx tailwindcss init -p
```

**frontend/tailwind.config.js**
```javascript
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {},
  },
  plugins: [],
}
```

**frontend/src/index.css**
```css
@tailwind base;
@tailwind components;
@tailwind utilities;
```

### 4. Configure Vite for Port 3000

**frontend/vite.config.ts**
```typescript
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    host: true,
    proxy: {
      '/api': {
        target: 'http://localhost:8000',
        changeOrigin: true,
      }
    }
  },
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src'),
    },
  },
})
```

### 5. Create API Service

**frontend/src/services/api.ts**
```typescript
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for adding auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor for handling errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// API endpoints
export const routesApi = {
  search: (params: any) => api.get('/api/routes/search', { params }),
  getById: (id: string) => api.get(`/api/routes/${id}`),
  calculate: (data: any) => api.post('/api/routes/calculate', data),
};

export const oasaApi = {
  getStops: () => api.get('/api/oasa/stops'),
  getArrivals: (stopId: string) => api.get(`/api/oasa/arrivals/${stopId}`),
  getLiveVehicles: (lineId: string) => api.get(`/api/oasa/vehicles/${lineId}`),
};

export const aiApi = {
  chat: (message: string) => api.post('/api/ai/chat', { message }),
  suggestRoute: (data: any) => api.post('/api/ai/suggest', data),
};
```

**frontend/.env**
```env
VITE_API_URL=http://localhost:8000
VITE_GOOGLE_MAPS_KEY=your-google-maps-key
```

### 6. Run Frontend Development Server

```powershell
# Make sure you're in frontend directory
cd frontend

# Start development server
pnpm dev

# Or with specific host
pnpm dev --host 0.0.0.0 --port 3000
```

**Expected Output:**
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:3000/
  ➜  Network: http://192.168.x.x:3000/
  ➜  press h + enter to show help
```

---

## Running Both Servers Simultaneously

### Option 1: Two Terminal Windows

**Terminal 1 (Backend):**
```powershell
cd C:\Users\nasso\Downloads\HackathonDim2025\backend
.\venv\Scripts\Activate.ps1
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

**Terminal 2 (Frontend):**
```powershell
cd C:\Users\nasso\Downloads\HackathonDim2025\frontend
pnpm dev
```

### Option 2: Concurrently (Recommended)

**Project Root package.json:**
```json
{
  "name": "athens-transit-app",
  "version": "1.0.0",
  "scripts": {
    "dev:backend": "cd backend && venv\\Scripts\\activate && uvicorn main:app --reload --port 8000",
    "dev:frontend": "cd frontend && pnpm dev",
    "dev": "concurrently \"pnpm:dev:backend\" \"pnpm:dev:frontend\"",
    "install:all": "cd backend && pip install -r requirements.txt && cd ../frontend && pnpm install"
  },
  "devDependencies": {
    "concurrently": "^8.2.2"
  }
}
```

```powershell
# Install concurrently
pnpm add -D concurrently

# Run both servers
pnpm dev
```

### Option 3: Docker Compose (Production-Ready)

**docker-compose.yml** (Project Root)
```yaml
version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://postgres:password@db:5432/athens_transit
      - REDIS_URL=redis://redis:6379
    depends_on:
      - db
      - redis
    volumes:
      - ./backend:/app
    command: uvicorn main:app --host 0.0.0.0 --port 8000 --reload

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - VITE_API_URL=http://localhost:8000
    volumes:
      - ./frontend:/app
      - /app/node_modules
    command: pnpm dev --host 0.0.0.0 --port 3000

  db:
    image: postgis/postgis:15-3.3
    environment:
      - POSTGRES_USER=postgres
      - POSTGRES_PASSWORD=password
      - POSTGRES_DB=athens_transit
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

**Run with Docker:**
```powershell
docker-compose up -d
```

---

## Project Structure Summary

```
HackathonDim2025/
│
├── backend/                    # Python FastAPI Backend
│   ├── venv/                  # Virtual environment
│   ├── main.py               # Main application (Port 8000)
│   ├── config.py             # Configuration
│   ├── requirements.txt      # Python dependencies
│   ├── .env                  # Environment variables
│   │
│   ├── routes/               # API routes
│   │   ├── routes.py
│   │   ├── users.py
│   │   ├── ai.py
│   │   └── oasa.py
│   │
│   ├── models/               # Database models
│   │   ├── user.py
│   │   ├── route.py
│   │   └── stop.py
│   │
│   ├── services/             # Business logic
│   │   ├── oasa_service.py
│   │   ├── ai_service.py
│   │   └── route_service.py
│   │
│   └── utils/                # Utilities
│       ├── auth.py
│       └── helpers.py
│
├── frontend/                  # React TypeScript Frontend
│   ├── node_modules/
│   ├── public/
│   ├── src/
│   │   ├── components/       # React components
│   │   ├── pages/           # Page components
│   │   ├── services/        # API services
│   │   ├── hooks/           # Custom hooks
│   │   ├── store/           # State management
│   │   ├── types/           # TypeScript types
│   │   ├── utils/           # Utility functions
│   │   ├── App.tsx
│   │   └── main.tsx
│   │
│   ├── package.json          # Dependencies
│   ├── vite.config.ts        # Vite config (Port 3000)
│   ├── tsconfig.json         # TypeScript config
│   ├── tailwind.config.js    # Tailwind config
│   └── .env                  # Environment variables
│
├── docker-compose.yml         # Docker orchestration
├── package.json              # Root package.json for scripts
└── README.md                 # Project documentation
```

---

## Quick Start Commands

```powershell
# 1. Clone/Navigate to project
cd C:\Users\nasso\Downloads\HackathonDim2025

# 2. Setup Backend
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
# Create .env file with your configuration
python main.py  # Starts on port 8000

# 3. Setup Frontend (in new terminal)
cd frontend
pnpm install
# Create .env file with VITE_API_URL
pnpm dev  # Starts on port 3000

# 4. Access Application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

---

## Troubleshooting

### Backend Issues

**Port 8000 already in use:**
```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill the process (replace PID with actual process ID)
taskkill /PID <PID> /F

# Or change port in main.py
uvicorn main:app --port 8001
```

**Virtual environment activation fails:**
```powershell
# Set execution policy
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Or use alternative activation
venv\Scripts\activate.bat
```

**Database connection fails:**
- Ensure PostgreSQL is running
- Check DATABASE_URL in .env
- Verify credentials and database exists

### Frontend Issues

**Port 3000 already in use:**
```powershell
# Change port in vite.config.ts or use:
pnpm dev --port 3001
```

**pnpm not found:**
```powershell
npm install -g pnpm
```

**CORS errors:**
- Ensure backend CORS is configured for http://localhost:3000
- Check proxy settings in vite.config.ts

---

# References

## Core Technologies
[Ollama](https://ollama.com/) - Local LLM execution
[Langchain](https://www.langchain.com/) - LLM application framework
[OASA Telematics API Documentation](https://oasa-telematics-api.readthedocs.io/en/latest/)
[OASA Telematics App](https://www.oasa.gr/en/passenger-service/tools/telematics-app/)
[OASA Telematics API GitHub](https://github.com/chrispanag/oasa-telematics-api)
[Google Maps API - SerpApi](https://serpapi.com/google-maps-api?gad_source=1&gad_campaignid=1061187028&gclid=CjwKCAiAoNbIBhB5EiwAZFbYGJGFHE0btCQ-qMyHhTshncGWxMGk-u06562hYb664gH56vvB8_ay_xoCDBwQAvD_BwE)
[Google AI Studio](https://aistudio.google.com)

## Frontend Frameworks & UI
[React](https://react.dev/) - Recommended for dynamic UI
[Angular](https://angular.dev/)
[Vue.js](https://vuejs.org/) - Progressive framework
[Svelte](https://svelte.dev/) - Compile-time framework
[Material UI (MUI)](https://mui.com/)
[Hero UI](https://www.heroui.com/)
[Tailwind CSS](https://tailwindcss.com/) - Utility-first CSS
[shadcn/ui](https://ui.shadcn.com/) - Re-usable components
[Ant Design](https://ant.design/) - Enterprise UI library
[Chakra UI](https://chakra-ui.com/) - Accessible component library
[GSAP Animation Library](https://gsap.com/)
[Bootstrap](https://www.w3schools.com/bootstrap5/)
[Framer Motion](https://www.framer.com/motion/) - React animation library

## Map & Geolocation Libraries
[Leaflet](https://leafletjs.com/) - Open-source map library
[Folium](https://python-visualization.github.io/folium/latest/) - Python wrapper for Leaflet
[Mapbox GL JS](https://docs.mapbox.com/mapbox-gl-js/) - Advanced mapping
[OpenLayers](https://openlayers.org/) - High-performance web mapping
[Deck.gl](https://deck.gl/) - WebGL-powered visualization
[Turf.js](https://turfjs.org/) - Geospatial analysis
[Google Maps JavaScript API](https://developers.google.com/maps/documentation/javascript)
[React Leaflet](https://react-leaflet.js.org/) - React components for Leaflet
[Geopy](https://geopy.readthedocs.io/) - Python geocoding library

## Backend Frameworks
[FastAPI](https://fastapi.tiangolo.com/) - **Recommended for Python**
[Flask](https://flask.palletsprojects.com/)
[Django](https://www.djangoproject.com/)
[NestJS](https://nestjs.com/) - **Recommended for TypeScript**
[Express.js](https://expressjs.com/)
[Fastify](https://www.fastify.io/)
[Hono](https://hono.dev/) - Ultra-fast edge framework
[tRPC](https://trpc.io/) - End-to-end typesafe APIs

## Database & Data Processing
[PostgreSQL with PostGIS](https://postgis.net/) - **Highly Recommended for geospatial**
[TimescaleDB](https://www.timescale.com/) - Time-series data extension
[Redis](https://redis.io/) - Caching and real-time data
[DuckDB](https://duckdb.org/) - Analytics on transit data
[Prisma](https://www.prisma.io/) - Type-safe ORM
[SQLAlchemy](https://www.sqlalchemy.org/) - Python ORM
[TypeORM](https://typeorm.io/) - TypeScript ORM

## AI & Machine Learning
[OpenAI API](https://platform.openai.com/docs/api-reference)
[Anthropic Claude API](https://docs.anthropic.com/)
[Google AI Studio](https://ai.google.dev/)
[Hugging Face](https://huggingface.co/)
[LangChain Python](https://python.langchain.com/)
[LangChain JS](https://js.langchain.com/)
[ChromaDB](https://www.trychroma.com/) - Vector database for RAG
[Pinecone](https://www.pinecone.io/) - Managed vector DB
[scikit-learn](https://scikit-learn.org/) - ML algorithms for predictions
[TensorFlow](https://www.tensorflow.org/) - Deep learning
[PyTorch](https://pytorch.org/) - Neural networks
[Prophet](https://facebook.github.io/prophet/) - Time-series forecasting

## Real-time & WebSocket
[Socket.IO](https://socket.io/) - Real-time bidirectional communication
[Pusher](https://pusher.com/) - Hosted WebSocket service
[Ably](https://ably.com/) - Real-time messaging platform
[Server-Sent Events (SSE)](https://developer.mozilla.org/en-US/docs/Web/API/Server-sent_events)

## Data Visualization & Analytics
[D3.js](https://d3js.org/) - Data visualization
[Chart.js](https://www.chartjs.org/) - Simple charts
[Recharts](https://recharts.org/) - React charts
[Plotly](https://plotly.com/) - Interactive graphs
[Apache ECharts](https://echarts.apache.org/) - Powerful visualization
[Pandas](https://pandas.pydata.org/) - Data analysis
[NumPy](https://numpy.org/) - Numerical computing

## API & Integration Tools
[Axios](https://axios-http.com/) - HTTP client
[SWR](https://swr.vercel.app/) - React data fetching
[React Query](https://tanstack.com/query) - Powerful async state management
[GraphQL](https://graphql.org/) - Query language
[Apollo Client](https://www.apollographql.com/) - GraphQL client
[tRPC](https://trpc.io/) - Type-safe API calls

## Testing & Quality
[Jest](https://jestjs.io/) - JavaScript testing
[Pytest](https://pytest.org/) - Python testing
[Cypress](https://www.cypress.io/) - E2E testing
[Playwright](https://playwright.dev/) - Browser automation
[ESLint](https://eslint.org/) - Linting
[Prettier](https://prettier.io/) - Code formatting

## DevOps & Deployment
[Docker](https://www.docker.com/) - Containerization
[Kubernetes](https://kubernetes.io/) - Container orchestration
[Vercel](https://vercel.com/) - Frontend deployment
[Railway](https://railway.app/) - Full-stack deployment
[Render](https://render.com/) - Cloud platform
[AWS](https://aws.amazon.com/) - Cloud services
[Google Cloud](https://cloud.google.com/) - Cloud platform
[Azure](https://azure.microsoft.com/) - Microsoft cloud

## Monitoring & Analytics
[Sentry](https://sentry.io/) - Error tracking
[LogRocket](https://logrocket.com/) - Session replay
[Google Analytics](https://analytics.google.com/)
[Mixpanel](https://mixpanel.com/) - Product analytics
[Prometheus](https://prometheus.io/) - Monitoring
[Grafana](https://grafana.com/) - Metrics visualization

## Weather & Environmental Data
[WeatherAPI](https://www.weatherapi.com/pricing.aspx)
[OpenWeatherMap](https://openweathermap.org/) - Weather data API
[AirVisual API](https://www.iqair.com/air-pollution-data-api) - Air quality data
[European Environment Agency API](https://www.eea.europa.eu/) - Environmental data

## Additional Useful Services
[Stripe](https://stripe.com/) - If adding payment for premium features
[Auth0](https://auth0.com/) - Authentication service
[Supabase](https://supabase.com/) - Backend as a service
[Firebase](https://firebase.google.com/) - Google's app platform
[Twilio](https://www.twilio.com/) - SMS notifications
[SendGrid](https://sendgrid.com/) - Email service

## Hardware & IoT (for PCB component)
[RC522 Datasheet](https://www.handsontec.com/dataspecs/RC522.pdf)
[ESP32 Documentation](https://docs.espressif.com/projects/esp-idf/)
[Arduino](https://www.arduino.cc/) - Alternative microcontroller
[MQTT](https://mqtt.org/) - IoT messaging protocol
[Blynk](https://blynk.io/) - IoT platform

## Learning Resources
[W3Schools - HTML](https://www.w3schools.com/html/default.asp)
[W3Schools - CSS](https://www.w3schools.com/css/default.asp)
[W3Schools - JavaScript](https://www.w3schools.com/js/default.asp)
[W3Schools - SQL](https://www.w3schools.com/sql/default.asp)
[W3Schools - Python](https://www.w3schools.com/python/default.asp)
[W3Schools - React](https://www.w3schools.com/react/default.asp)
[W3Schools - TypeScript](https://www.w3schools.com/typescript/index.php)
[W3Schools - PostgreSQL](https://www.w3schools.com/postgresql/index.php)
[W3Schools - MongoDB](https://www.w3schools.com/mongodb/index.php)
[W3Schools - AI](https://www.w3schools.com/ai/default.asp)
[MDN Web Docs](https://developer.mozilla.org/) - Comprehensive web documentation
[freeCodeCamp](https://www.freecodecamp.org/) - Free coding courses

# General Knowledge

## API

Application Programming Interface (API) is a set of rules that allows different software entities to communicate with each other. APIs define the methods and data formats that applications can use to request and exchange information.

**Key Concepts:**
- **Endpoints**: Specific URLs where API resources are accessed
- **HTTP Methods**: GET (retrieve), POST (create), PUT/PATCH (update), DELETE (remove)
- **Request/Response**: Client sends request with parameters; server returns data (typically JSON/XML)
- **Authentication**: API keys, OAuth tokens, JWT, or Bearer tokens for secure access
- **Rate Limiting**: Restrictions on number of requests to prevent abuse
- **Status Codes**: HTTP codes indicating success (200), errors (400, 500), etc.

### API Types and Architectures

**REST (Representational State Transfer):**
- **Architecture**: Resource-based, uses standard HTTP methods
- **Data Format**: Typically JSON, sometimes XML
- **Characteristics**: Stateless, cacheable, uniform interface
- **Advantages**: Simple, widely adopted, great for CRUD operations
- **Use Cases**: Most web and mobile applications, public APIs
- **Example**:
  ```http
  GET /api/routes/123
  POST /api/users
  PUT /api/routes/123
  DELETE /api/routes/123
  ```

**GraphQL:**
- **Architecture**: Query language that lets clients request specific data
- **Data Format**: JSON with schema definition
- **Characteristics**: Single endpoint, flexible queries, strongly typed
- **Advantages**: Eliminates over-fetching/under-fetching, reduces API calls
- **Use Cases**: Complex data requirements, mobile apps with bandwidth constraints
- **Example**:
  ```graphql
  query {
    route(id: "123") {
      name
      stops {
        name
        location
      }
    }
  }
  ```

**WebSocket APIs:**
- **Architecture**: Bidirectional, persistent connection
- **Data Format**: JSON, binary, or text
- **Characteristics**: Real-time, event-driven, low latency
- **Advantages**: Push notifications, live updates, continuous data streams
- **Use Cases**: Chat apps, live tracking, real-time dashboards, gaming
- **Example**: Real-time bus location updates

**gRPC (Google Remote Procedure Call):**
- **Architecture**: High-performance RPC framework using Protocol Buffers
- **Data Format**: Binary (Protocol Buffers)
- **Characteristics**: Strongly typed, code generation, HTTP/2 based
- **Advantages**: Fast, efficient, built-in streaming
- **Use Cases**: Microservices communication, low-latency services

**SOAP (Simple Object Access Protocol):**
- **Architecture**: XML-based protocol with strict standards
- **Data Format**: XML only
- **Characteristics**: Highly structured, enterprise-focused, WS-Security
- **Advantages**: Built-in error handling, ACID compliance
- **Use Cases**: Banking, payment gateways, legacy enterprise systems

**Comparison:**
| Feature | REST | GraphQL | WebSocket | gRPC |
|---------|------|---------|-----------|------|
| Performance | Good | Good | Excellent | Excellent |
| Real-time | No | With subscriptions | Yes | With streaming |
| Learning Curve | Easy | Moderate | Moderate | Steep |
| Browser Support | Excellent | Excellent | Good | Limited |
| Best For | General APIs | Complex queries | Real-time data | Microservices |

### Python Packages for API Development

**FastAPI:**
- **Type**: Modern, high-performance web framework for building APIs
- **Features**: 
  - Automatic interactive documentation (Swagger UI, ReDoc)
  - Type hints and data validation with Pydantic
  - Async support for high performance
  - Built-in dependency injection
  - OAuth2 and JWT authentication
- **Best For**: Modern REST APIs, microservices, high-performance applications
- **Example**:
  ```python
  from fastapi import FastAPI
  
  app = FastAPI()
  
  @app.get("/routes/{route_id}")
  async def get_route(route_id: int):
      return {"route_id": route_id, "name": "Route A"}
  ```

**Flask:**
- **Type**: Lightweight, flexible micro-framework
- **Features**:
  - Minimalist and unopinionated
  - Large ecosystem of extensions
  - Jinja2 templating engine
  - Built-in development server
  - RESTful request dispatching
- **Best For**: Small to medium APIs, prototypes, learning
- **Extensions**: Flask-RESTful, Flask-RESTX, Flask-SocketIO

**Django REST Framework (DRF):**
- **Type**: Powerful toolkit for building Web APIs on Django
- **Features**:
  - Browsable API for testing
  - Serialization for data validation
  - Authentication and permissions
  - ViewSets and routers
  - Throttling and pagination
- **Best For**: Complex APIs with Django ORM, enterprise applications

**Uvicorn:**
- **Type**: Lightning-fast ASGI server
- **Features**:
  - Runs FastAPI and other ASGI applications
  - HTTP/1.1 and WebSocket support
  - Async/await support
  - Hot reload for development
  - Production-ready with Gunicorn
- **Best For**: Running async Python web applications
- **Usage**: `uvicorn main:app --reload`

**Gunicorn:**
- **Type**: Python WSGI HTTP Server for UNIX
- **Features**:
  - Pre-fork worker model
  - Multiple worker types (sync, async, threads)
  - Graceful worker management
  - Production-ready and battle-tested
- **Best For**: Production deployment of Flask, Django apps
- **Usage**: `gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app`

**Starlette:**
- **Type**: Lightweight ASGI framework (FastAPI is built on it)
- **Features**:
  - WebSocket support
  - GraphQL support
  - Background tasks
  - Middleware support
- **Best For**: Building custom async frameworks

**Additional Python API Libraries:**
- **aiohttp**: Async HTTP client/server
- **Tornado**: Web framework and async networking library
- **Sanic**: Async web framework for fast HTTP responses
- **Quart**: Async reimplementation of Flask
- **Strawberry**: Python GraphQL library
- **Graphene**: GraphQL framework for Python

### Python Packages for AI API Integration

**OpenAI Python SDK:**
- **Type**: Official OpenAI API client
- **Features**:
  - GPT-4, GPT-3.5-turbo, DALL-E, Whisper, Embeddings
  - Async support
  - Streaming responses
  - Function calling
  - Vision API (image understanding)
- **Installation**: `pip install openai`
- **Example**:
  ```python
  from openai import OpenAI
  
  client = OpenAI(api_key="your-api-key")
  response = client.chat.completions.create(
      model="gpt-4",
      messages=[{"role": "user", "content": "Best route to Acropolis?"}]
  )
  ```

**Anthropic SDK:**
- **Type**: Claude AI API client
- **Features**:
  - Claude 3 (Opus, Sonnet, Haiku)
  - 200K token context window
  - Vision capabilities
  - Streaming support
- **Installation**: `pip install anthropic`
- **Best For**: Long-form analysis, complex reasoning

**LangChain:**
- **Type**: Framework for LLM applications
- **Features**:
  - Chain multiple LLM calls
  - RAG (Retrieval-Augmented Generation)
  - Vector store integration
  - Agent systems with tools
  - Memory management
  - Support for 100+ LLM providers
- **Installation**: `pip install langchain langchain-openai langchain-community`
- **Example**:
  ```python
  from langchain.llms import OpenAI
  from langchain.chains import LLMChain
  from langchain.prompts import PromptTemplate
  
  prompt = PromptTemplate(
      input_variables=["origin", "destination"],
      template="Find eco-friendly route from {origin} to {destination}"
  )
  chain = LLMChain(llm=OpenAI(), prompt=prompt)
  result = chain.run(origin="Syntagma", destination="Piraeus")
  ```

**LlamaIndex (formerly GPT Index):**
- **Type**: Data framework for LLM applications
- **Features**:
  - Connect custom data to LLMs
  - Smart indexing and retrieval
  - Document loaders and parsers
  - Query engines
- **Installation**: `pip install llama-index`
- **Best For**: Building search and Q&A over documents

**Hugging Face Transformers:**
- **Type**: State-of-the-art NLP models
- **Features**:
  - 100,000+ pre-trained models
  - PyTorch and TensorFlow support
  - Text generation, classification, translation
  - Local model execution
  - Pipeline API for easy use
- **Installation**: `pip install transformers torch`
- **Example**:
  ```python
  from transformers import pipeline
  
  classifier = pipeline("sentiment-analysis")
  result = classifier("The bus route is very efficient!")
  ```

**Cohere Python SDK:**
- **Type**: Enterprise AI platform
- **Features**:
  - Generate, embed, classify, summarize
  - Multilingual support
  - Semantic search
- **Installation**: `pip install cohere`

**Google Generative AI (Gemini):**
- **Type**: Google's multimodal AI API
- **Features**:
  - Gemini Pro and Ultra models
  - Text, image, video understanding
  - Long context windows
  - Free tier available
- **Installation**: `pip install google-generativeai`
- **Example**:
  ```python
  import google.generativeai as genai
  
  genai.configure(api_key="your-api-key")
  model = genai.GenerativeModel('gemini-pro')
  response = model.generate_content("Suggest Athens metro routes")
  ```

**Ollama Python Client:**
- **Type**: Local LLM management
- **Features**:
  - Run Llama, Mistral, CodeLlama locally
  - No API keys required
  - Complete privacy
  - Simple Python API
- **Installation**: `pip install ollama`
- **Example**:
  ```python
  import ollama
  
  response = ollama.chat(model='llama2', messages=[
    {'role': 'user', 'content': 'Plan a route using public transport'}
  ])
  ```

**Pinecone:**
- **Type**: Vector database for AI
- **Features**:
  - Semantic search
  - Store and query embeddings
  - Real-time updates
  - Hybrid search
- **Installation**: `pip install pinecone-client`
- **Best For**: RAG applications, similarity search

**ChromaDB:**
- **Type**: Open-source embedding database
- **Features**:
  - Local-first vector store
  - Built-in embedding functions
  - Similarity search
  - Easy integration with LangChain
- **Installation**: `pip install chromadb`

**Weaviate Client:**
- **Type**: Vector search engine
- **Features**:
  - GraphQL and REST APIs
  - Hybrid search (vector + keyword)
  - Multi-modal support
- **Installation**: `pip install weaviate-client`

**Guidance:**
- **Type**: Prompt engineering framework by Microsoft
- **Features**:
  - Control LLM generation
  - Structured outputs
  - Template language
- **Installation**: `pip install guidance`

**Additional AI Libraries:**
- **tiktoken**: OpenAI's tokenizer for counting tokens
- **sentence-transformers**: Sentence embeddings
- **instructor**: Structured LLM outputs with Pydantic
- **marvin**: AI toolkit for building applications
- **autogen**: Multi-agent conversation framework
- **semantic-kernel**: Microsoft's LLM orchestration SDK

### TypeScript/Node.js Packages for API Development

**Express.js:**
- **Type**: Fast, minimalist web framework for Node.js
- **Features**:
  - Robust routing system
  - HTTP utility methods and middleware
  - Template engines support
  - Large ecosystem of plugins
  - Content negotiation
- **Best For**: REST APIs, web applications, microservices
- **Example**:
  ```typescript
  import express from 'express';
  
  const app = express();
  
  app.get('/routes/:id', (req, res) => {
    res.json({ id: req.params.id, name: 'Route A' });
  });
  
  app.listen(3000);
  ```

**NestJS:**
- **Type**: Progressive Node.js framework with TypeScript
- **Features**:
  - Angular-inspired architecture with decorators
  - Built-in dependency injection
  - Support for REST, GraphQL, WebSockets, gRPC
  - Module-based architecture
  - Built-in validation, authentication, testing
  - Microservices support
- **Best For**: Enterprise applications, scalable microservices
- **Example**:
  ```typescript
  @Controller('routes')
  export class RoutesController {
    @Get(':id')
    findOne(@Param('id') id: string) {
      return { id, name: 'Route A' };
    }
  }
  ```

**Fastify:**
- **Type**: Fast and low overhead web framework
- **Features**:
  - Schema-based validation with JSON Schema
  - High performance (20-30% faster than Express)
  - Plugin architecture
  - TypeScript support
  - Logging with Pino
- **Best For**: High-performance APIs, microservices
- **Benchmark**: ~30,000 req/sec vs Express ~15,000 req/sec

**Koa:**
- **Type**: Next-generation web framework by Express team
- **Features**:
  - Async/await support (no callbacks)
  - Lightweight and modular
  - Cascading middleware
  - Better error handling
- **Best For**: Modern async APIs, lightweight microservices

**Hono:**
- **Type**: Ultra-fast web framework for edge computing
- **Features**:
  - Works on Cloudflare Workers, Deno, Bun
  - Extremely small and fast
  - Express-like syntax
  - Built-in TypeScript support
- **Best For**: Edge functions, serverless APIs

**Apollo Server:**
- **Type**: GraphQL server for Node.js
- **Features**:
  - Works with Express, Koa, Fastify
  - Schema-first or code-first approach
  - Subscriptions for real-time data
  - Built-in caching and tracing
  - Integrates with Apollo Studio
- **Best For**: GraphQL APIs

**tRPC:**
- **Type**: End-to-end typesafe APIs
- **Features**:
  - No code generation or schemas
  - TypeScript inference across client/server
  - Works with React, Next.js
  - Automatic type safety
- **Best For**: Full-stack TypeScript applications

**Socket.IO:**
- **Type**: Real-time bidirectional communication
- **Features**:
  - WebSocket with fallbacks
  - Automatic reconnection
  - Room and namespace support
  - Broadcasting capabilities
- **Best For**: Real-time features (chat, live tracking)

**Additional TypeScript/Node.js Libraries:**
- **Hapi**: Enterprise-grade framework with built-in validation
- **Restify**: Framework optimized for REST APIs
- **LoopBack**: API framework with CLI and ORM
- **AdonisJS**: Full-stack MVC framework
- **TypeGraphQL**: Create GraphQL schemas with TypeScript classes
- **Prisma**: Next-generation ORM with type safety
- **TypeORM**: ORM supporting TypeScript and JavaScript

### TypeScript/Node.js Packages for AI API Integration

**OpenAI Node.js SDK:**
- **Type**: Official OpenAI API client for Node.js
- **Features**:
  - TypeScript support with full type definitions
  - GPT-4, GPT-3.5-turbo, DALL-E, Whisper
  - Streaming responses
  - Function calling
  - Async/await and Promise-based
- **Installation**: `npm install openai`
- **Example**:
  ```typescript
  import OpenAI from 'openai';
  
  const openai = new OpenAI({ apiKey: process.env.OPENAI_API_KEY });
  
  const completion = await openai.chat.completions.create({
    model: "gpt-4",
    messages: [{ role: "user", content: "Best bus route to Acropolis?" }],
  });
  ```

**@anthropic-ai/sdk:**
- **Type**: Claude AI API client
- **Features**:
  - Claude 3 (Opus, Sonnet, Haiku)
  - TypeScript-first design
  - Streaming support
  - Vision capabilities
- **Installation**: `npm install @anthropic-ai/sdk`

**LangChain.js:**
- **Type**: JavaScript/TypeScript LLM framework
- **Features**:
  - Chains and agents
  - RAG implementation
  - Vector store integration
  - Multiple LLM providers
  - Memory management
  - Tool integration
- **Installation**: `npm install langchain @langchain/openai`
- **Example**:
  ```typescript
  import { ChatOpenAI } from "@langchain/openai";
  import { PromptTemplate } from "langchain/prompts";
  
  const model = new ChatOpenAI({ modelName: "gpt-4" });
  const prompt = PromptTemplate.fromTemplate(
    "Find eco-friendly route from {origin} to {destination}"
  );
  const chain = prompt.pipe(model);
  const result = await chain.invoke({
    origin: "Syntagma",
    destination: "Piraeus"
  });
  ```

**Vercel AI SDK:**
- **Type**: AI toolkit for TypeScript
- **Features**:
  - Unified API for multiple AI providers
  - React hooks for AI features
  - Streaming UI components
  - Edge runtime support
  - Built-in rate limiting
- **Installation**: `npm install ai`
- **Example**:
  ```typescript
  import { OpenAIStream, StreamingTextResponse } from 'ai';
  import OpenAI from 'openai';
  
  const openai = new OpenAI();
  const response = await openai.chat.completions.create({
    model: 'gpt-4',
    stream: true,
    messages: [{ role: 'user', content: 'Route suggestion?' }],
  });
  const stream = OpenAIStream(response);
  return new StreamingTextResponse(stream);
  ```

**@google/generative-ai:**
- **Type**: Google Gemini API client
- **Features**:
  - Gemini Pro and Ultra models
  - Multimodal input (text, images)
  - TypeScript support
  - Free tier available
- **Installation**: `npm install @google/generative-ai`
- **Example**:
  ```typescript
  import { GoogleGenerativeAI } from "@google/generative-ai";
  
  const genAI = new GoogleGenerativeAI(process.env.API_KEY);
  const model = genAI.getGenerativeModel({ model: "gemini-pro" });
  const result = await model.generateContent("Athens metro route");
  ```

**Ollama JavaScript Library:**
- **Type**: Local LLM integration
- **Features**:
  - Run models locally
  - TypeScript support
  - Streaming responses
  - No API keys needed
- **Installation**: `npm install ollama`
- **Example**:
  ```typescript
  import ollama from 'ollama';
  
  const response = await ollama.chat({
    model: 'llama2',
    messages: [{ role: 'user', content: 'Plan transit route' }],
  });
  ```

**@pinecone-database/pinecone:**
- **Type**: Vector database client
- **Features**:
  - TypeScript-first
  - Semantic search
  - Embedding storage
  - Real-time queries
- **Installation**: `npm install @pinecone-database/pinecone`

**chromadb:**
- **Type**: Vector database for Node.js
- **Features**:
  - Local or remote deployment
  - Easy integration
  - Collection management
- **Installation**: `npm install chromadb`

**Cohere Node SDK:**
- **Type**: Enterprise AI API
- **Features**:
  - Text generation
  - Embeddings
  - Classification
  - Semantic search
- **Installation**: `npm install cohere-ai`

**Hugging Face Inference:**
- **Type**: Access to HF models via API
- **Features**:
  - 100,000+ models
  - Inference API
  - TypeScript support
- **Installation**: `npm install @huggingface/inference`
- **Example**:
  ```typescript
  import { HfInference } from '@huggingface/inference';
  
  const hf = new HfInference(process.env.HF_TOKEN);
  const result = await hf.textGeneration({
    model: 'gpt2',
    inputs: 'The best route to',
  });
  ```

**transformers.js:**
- **Type**: Run transformers in browser/Node.js
- **Features**:
  - Local model execution
  - No server required
  - WebAssembly and WebGPU support
  - Zero external dependencies
- **Installation**: `npm install @xenova/transformers`

**ai-functions:**
- **Type**: Type-safe AI functions
- **Features**:
  - Zod schema validation
  - Automatic prompt generation
  - Multiple provider support
- **Installation**: `npm install ai-functions`

**GPT-tokenizer:**
- **Type**: Token counting for OpenAI models
- **Features**:
  - Accurate token estimation
  - Cost calculation
  - Browser and Node.js support
- **Installation**: `npm install gpt-tokenizer`

**LlamaIndex.TS:**
- **Type**: Data framework for LLMs in TypeScript
- **Features**:
  - Document loading
  - Vector indexing
  - Query engines
- **Installation**: `npm install llamaindex`

**Additional AI/ML Libraries:**
- **replicate**: Run ML models via API
- **@modelfusion/modelfusion**: Unified AI/ML API
- **voy**: Browser-based vector search
- **weaviate-ts-client**: Weaviate vector database
- **ai-jsx**: AI-powered JSX components
- **mastra**: AI agent framework for TypeScript
- **instructor-js**: Structured outputs from LLMs

**Middleware & Utilities:**
- **cors**: Enable CORS in Express/Node.js apps
- **helmet**: Security middleware for Express
- **morgan**: HTTP request logger
- **joi / zod**: Schema validation libraries
- **passport**: Authentication middleware
- **multer**: File upload handling
- **compression**: Response compression

**API Documentation Tools:**
- **Swagger/OpenAPI**: API documentation standard
- **Redoc**: OpenAPI documentation renderer
- **Postman**: API testing and documentation
- **Insomnia**: REST and GraphQL client

### Recommended Stack for Your Project

**For Python Backend:**
```
FastAPI + Uvicorn + PostgreSQL + SQLAlchemy
- FastAPI for REST API endpoints
- Uvicorn for high-performance async server
- PostgreSQL with PostGIS for location data
- SQLAlchemy ORM for database operations
```

**For TypeScript/Node.js Backend:**
```
NestJS + PostgreSQL + Prisma + Apollo (optional)
- NestJS for structured, scalable architecture
- Prisma for type-safe database queries
- Apollo Server if using GraphQL
- Socket.IO for real-time bus tracking
```

**API Design for Athens Transit App:**
- **REST endpoints** for user management, routes, preferences
- **GraphQL** for complex queries (routes with stops, schedules, real-time data)
- **WebSocket** for live bus location updates and notifications
- **Integration with OASA API** for real-time transit data
- **Google Maps API** for routing and mapping

## Frontend

Frontend is the part of a software application that users interact with directly. It encompasses the visual elements, layout, and overall user experience of the application. Frontend development involves creating the user interface (UI) using technologies such as HTML, CSS, and JavaScript.

**Core Technologies:**
- **HTML**: Markup language that structures web content and defines semantic elements
- **CSS**: Styling language for visual presentation, layout, animations, and responsive design
- **JavaScript**: Programming language for interactivity, dynamic behavior, and client-side logic

**Popular Frameworks & Libraries:**
- **React**: Component-based library by Meta for building dynamic UIs with virtual DOM
- **Angular**: Full-featured TypeScript framework by Google with dependency injection
- **Vue.js**: Progressive framework with reactive data binding and component system
- **Svelte**: Compiler-based framework that generates optimized vanilla JavaScript

**UI Component Libraries:**
- **Material UI (MUI)**: React components implementing Google's Material Design
- **Hero UI**: Modern component library for building beautiful interfaces
- **Bootstrap**: CSS framework for responsive, mobile-first design
- **Tailwind CSS**: Utility-first CSS framework for rapid UI development
- **Radix UI**: Accessible, unstyled components for React

**Key Responsibilities:**
- **Responsive Design**: Adapting layouts for multiple screen sizes and devices
- **Performance Optimization**: Lazy loading, code splitting, image optimization
- **Accessibility**: WCAG compliance, keyboard navigation, screen reader support
- **State Management**: Redux, Zustand, Context API, or framework-specific solutions
- **API Integration**: Fetching and managing data from backend services
- **Animation**: GSAP, Framer Motion for smooth user interactions

**Best Practices:**
- Component reusability and modular architecture
- Progressive enhancement and graceful degradation
- Cross-browser compatibility testing
- SEO optimization (meta tags, semantic HTML, server-side rendering)
- Security measures (XSS prevention, CSRF protection, input sanitization)

## Backend

Backend is the server-side of a software application that handles business logic, database operations, authentication, and server configuration. It processes requests from the frontend, manages data persistence, and ensures security and scalability.

**Core Responsibilities:**
- **Database Management**: CRUD operations, queries, migrations, indexing
- **Business Logic**: Core application functionality, rules, and computations
- **Authentication & Authorization**: User identity verification, access control, session management
- **API Development**: RESTful or GraphQL endpoints for frontend communication
- **Security**: Input validation, encryption, rate limiting, protection against attacks
- **Performance**: Caching, query optimization, load balancing
- **Integration**: Third-party services, payment gateways, email services

**Popular Technologies:**
- **Node.js/Express**: JavaScript runtime for fast, scalable server applications
- **Python/Django/Flask**: Python frameworks for rapid development and clean architecture
- **Java/Spring Boot**: Enterprise-grade framework for robust applications
- **Go**: High-performance language for concurrent processing
- **Ruby on Rails**: Convention-over-configuration web framework

**Architecture Patterns:**
- **MVC** (Model-View-Controller): Separates data, presentation, and logic
- **Microservices**: Independent, loosely-coupled services communicating via APIs
- **Serverless**: Cloud functions (AWS Lambda, Azure Functions) running on-demand
- **Monolithic**: Single, unified application structure
- **Event-Driven**: Asynchronous messaging and event processing

**Database Interaction:**
- **ORMs** (Object-Relational Mapping): Sequelize, SQLAlchemy, Hibernate
- **Query Builders**: Knex.js, TypeORM for type-safe database queries
- **Connection Pooling**: Efficient database connection management
- **Transactions**: ACID compliance for data integrity

**Common Middleware:**
- Request logging and monitoring
- CORS (Cross-Origin Resource Sharing) configuration
- Compression and response optimization
- Error handling and exception management

## Ollama

Ollama is an open-source tool that allows you to run large language models (LLMs) locally on your machine. It simplifies the process of downloading, running, and managing AI models without requiring cloud services, API keys, or sending data to external servers.

**Key Features:**
- **Local Execution**: Run models privately on your hardware with complete data privacy
- **Model Library**: Access to models like Llama 2, Llama 3, Mistral, CodeLlama, Phi, and more
- **Simple CLI**: Intuitive command-line interface for model management
- **API Compatibility**: RESTful API compatible with OpenAI's format for easy integration
- **Resource Efficient**: Optimized for consumer-grade hardware with automatic GPU acceleration
- **Multi-Platform**: Available for macOS, Linux, and Windows

**Common Use Cases:**
- Private AI assistants without data leaving your machine
- Development and testing of AI-powered applications
- Learning and experimentation with LLMs
- Building chatbots and code assistants
- RAG (Retrieval-Augmented Generation) applications
- Content generation and summarization

**Basic Commands:**
```bash
ollama run llama2              # Run a model interactively
ollama pull mistral            # Download a model
ollama list                    # Show installed models
ollama rm model-name           # Remove a model
ollama serve                   # Start API server
```

**API Integration:**
```python
import requests

response = requests.post('http://localhost:11434/api/generate', 
    json={
        'model': 'llama2',
        'prompt': 'Why is the sky blue?'
    })
```

**Advantages:**
- No subscription costs or API usage fees
- Complete data privacy and security
- No internet dependency after model download
- Customizable and extensible

## Langchain

Langchain is a comprehensive framework for developing applications powered by language models. It provides tools, abstractions, and integrations for building context-aware, reasoning applications that can interact with various data sources, APIs, and external tools.

**Core Components:**
- **Models**: Interfaces to LLMs (OpenAI, Anthropic, Ollama, local models)
- **Prompts**: Templates and prompt engineering utilities for consistent model inputs
- **Chains**: Sequences of calls combining models, data processing, and logic
- **Agents**: Autonomous systems that use LLMs to decide actions and use tools
- **Memory**: Persist conversational context and state between interactions
- **Retrievers**: Interface with vector stores and document databases for RAG
- **Tools**: Connect LLMs to external APIs, calculators, search engines, etc.

**Key Capabilities:**
- **RAG** (Retrieval-Augmented Generation): Enhance responses with external knowledge
- **Document Loading**: Parse PDFs, Word docs, web pages, databases, etc.
- **Vector Stores**: Integrate with Pinecone, Chroma, FAISS, Weaviate for semantic search
- **Tool Integration**: Connect LLMs to APIs, databases, web search, and custom functions
- **Conversational AI**: Build chatbots with memory and context awareness
- **Multi-Modal**: Process text, images, audio, and structured data

**Architecture Patterns:**
```python
from langchain import OpenAI, VectorDBQA
from langchain.document_loaders import TextLoader
from langchain.vectorstores import Chroma

# Load documents
loader = TextLoader('documentation.txt')
documents = loader.load()

# Create vector store
vectorstore = Chroma.from_documents(documents)

# Create QA chain
qa = VectorDBQA.from_chain_type(
    llm=OpenAI(),
    chain_type="stuff",
    vectorstore=vectorstore
)

# Query
response = qa.run("What is the main feature?")
```

**Example Use Cases:**
- Question-answering systems over custom documentation
- Intelligent search and recommendation engines
- Automated customer support agents
- Data analysis and report generation
- Code generation and debugging assistants
- Research and summarization tools

**Integration with Ollama:**
Langchain seamlessly integrates with Ollama for local LLM execution:
```python
from langchain.llms import Ollama
llm = Ollama(model="llama2")
```

**Advanced Features:**
- Agent types: ReAct, Self-Ask, Plan-and-Execute
- Custom tool creation for domain-specific tasks
- Streaming responses for real-time interactions
- Callback handlers for logging and monitoring
- Output parsers for structured data extraction

## Google Maps

Google Maps Platform is a comprehensive suite of APIs that provide mapping, location, navigation, and place discovery services. Developers can integrate interactive maps, geolocation features, route planning, and rich place data into their applications.

**Main APIs:**
- **Maps JavaScript API**: Embed interactive, customizable maps in web applications
- **Places API**: Search for places, get details, photos, reviews, and business information
- **Directions API**: Calculate optimal routes between locations with multiple modes
- **Geocoding API**: Convert addresses to coordinates (geocoding) and vice versa (reverse geocoding)
- **Distance Matrix API**: Calculate travel time and distance for multiple origins/destinations
- **Geolocation API**: Determine device location using WiFi, cell towers, and GPS
- **Roads API**: Snap GPS coordinates to roads, find nearest roads
- **Time Zone API**: Get time zone information for coordinates

**Key Features:**
- **Custom Styling**: Brand maps with custom colors, icons, and visual themes
- **Overlays**: Add markers, polylines, polygons, info windows, and custom layers
- **Marker Clustering**: Group nearby markers for better performance and UX
- **Heatmaps**: Visualize density and distribution of data points
- **Street View**: Embed panoramic street-level imagery
- **Traffic Layer**: Real-time traffic information and incident reports
- **Transit Layer**: Public transportation routes and stations
- **Autocomplete**: Address and place suggestions as users type

**Common Applications:**
- Store locators and business directories
- Ride-sharing and delivery tracking apps
- Travel planning and navigation tools
- Real estate property search with map visualization
- Event and location-based services
- Fleet management and logistics optimization
- Tourism and city guide applications

**Route Optimization for Eco-Friendly Transit:**
For your hackathon project, Google Maps APIs can:
- Calculate multiple route options (driving, walking, cycling, transit)
- Provide transit schedules and real-time updates
- Estimate travel times and distances
- Support multi-modal routing (combine walking + transit)
- Integrate with OASA data for Athens-specific transit information

**Pricing Considerations:**
- Free tier with monthly credit ($200/month)
- Pay-as-you-go after free tier
- Consider caching responses to reduce API calls
- Use API key restrictions for security

## OASA Telematics

OASA Telematics is the real-time passenger information system for Athens Urban Transport Organization (OASA - Οργανισμός Αστικών Συγκοινωνιών Αθηνών). It provides live data about public transportation including buses, trolleys, trams, and metro services throughout the Athens metropolitan area.

**API Capabilities:**
- **Real-time Vehicle Locations**: GPS coordinates and status of active vehicles
- **Route Information**: Detailed route data, waypoints, and schedules
- **Stop/Station Data**: Information about all transit stops and stations
- **Estimated Arrival Times**: Real-time predictions for vehicle arrivals at stops
- **Line Details**: Operating lines, their routes, and characteristics
- **Schedule Information**: Timetables and service frequency

**Available Data:**
- Bus lines (over 300 routes)
- Trolley lines (electric buses)
- Tram lines (covering coastal and central areas)
- Metro lines (Lines 1, 2, 3, and 4)
- Suburban railway connections
- Stop coordinates and names
- Vehicle capacity and accessibility info

**Use Cases for Your Project:**
- **Route Planning**: Integrate with Google Maps for multi-modal routing
- **Real-time Updates**: Show live arrival times to reduce wait times
- **Eco-Friendly Options**: Prioritize public transit over private vehicles
- **Crowding Predictions**: Help users avoid overcrowded vehicles
- **Tourist Routes**: Special itineraries using public transport
- **Accessibility**: Identify wheelchair-accessible routes and vehicles
- **Cost Analysis**: Calculate and compare transportation costs

**API Access Methods:**
1. **Official OASA Telematics API**: Direct access to real-time data
2. **Community Libraries**: Python/Node.js wrappers (e.g., chrispanag/oasa-telematics-api)
3. **Web Scraping**: OASA website as fallback (less reliable)

**Example Endpoints:**
```javascript
// Get stops on a route
GET /api/stops/{routeCode}

// Get live arrivals at a stop
GET /api/arrivals/{stopCode}

// Get vehicle locations for a line
GET /api/vehicles/{lineCode}
```

**Integration Strategy:**
- Combine OASA data with Google Maps for comprehensive routing
- Use AI (Ollama/Langchain) to provide intelligent recommendations
- Cache frequently accessed data to reduce API load
- Implement fallback mechanisms for API downtime
- Consider data freshness (update intervals)

**Benefits for Athens Commuters:**
- Reduce carbon footprint by promoting public transit
- Minimize waiting times with accurate predictions
- Provide seamless intermodal journey planning
- Help tourists navigate Athens efficiently
- Reduce traffic congestion through better transit information

## SQL

Structured Query Language (SQL) is a standardized programming language for managing and manipulating relational databases. It allows users to create, read, update, and delete data (CRUD operations), as well as define database structures, set permissions, and perform complex queries and analytics.

**Core Operations:**
```sql
-- CREATE
INSERT INTO users (name, email, age) VALUES ('John Doe', 'john@example.com', 28);

-- READ
SELECT * FROM users WHERE age > 18 ORDER BY name;

-- UPDATE
UPDATE users SET email = 'newemail@example.com' WHERE id = 1;

-- DELETE
DELETE FROM users WHERE id = 1;
```

**Key Concepts:**
- **Tables**: Structured data storage with rows (records) and columns (fields)
- **Primary Keys**: Unique identifiers for table rows (e.g., `id`)
- **Foreign Keys**: References to records in other tables for relationships
- **Joins**: Combine data from multiple tables (INNER, LEFT, RIGHT, FULL, CROSS)
- **Indexes**: Improve query performance by creating fast lookup structures
- **Transactions**: Ensure data integrity with ACID properties (Atomicity, Consistency, Isolation, Durability)
- **Views**: Virtual tables based on query results
- **Stored Procedures**: Reusable SQL code blocks

**Advanced Features:**
- **Aggregation**: SUM, AVG, COUNT, MAX, MIN with GROUP BY
- **Subqueries**: Nested queries for complex logic
- **CTEs** (Common Table Expressions): Readable, reusable query components
- **Window Functions**: RANK, ROW_NUMBER, LAG, LEAD for analytics
- **Constraints**: NOT NULL, UNIQUE, CHECK for data validation

### SQLite

SQLite is a lightweight, serverless, self-contained SQL database engine. It stores the entire database in a single file, making it ideal for embedded applications, mobile apps, and local storage needs.

**Characteristics:**
- **Zero Configuration**: No setup, installation, or administration required
- **Cross-Platform**: Works on Windows, macOS, Linux, iOS, Android
- **Compact**: Small footprint (~600KB library size)
- **Reliable**: Fully ACID-compliant with atomic transactions
- **Self-Contained**: No external dependencies or separate server process
- **Public Domain**: Free for any use, including commercial

**Best For:**
- Mobile applications (iOS, Android native apps)
- Desktop applications requiring local data
- Browser storage (IndexedDB backend, Electron apps)
- Embedded systems and IoT devices
- Development and testing environments
- Small to medium websites (< 100K hits/day)
- File format for application data
- Prototyping and proof of concepts

**Limitations:**
- Limited concurrency for write operations (one writer at a time)
- No network access (designed for local use)
- Maximum database size: 281 terabytes (practically unlimited)
- Not suitable for high-concurrency write-heavy applications

**Example Usage:**
```python
import sqlite3

# Connect (creates file if not exists)
conn = sqlite3.connect('app_data.db')
cursor = conn.cursor()

# Create table
cursor.execute('''CREATE TABLE IF NOT EXISTS routes
                  (id INTEGER PRIMARY KEY, name TEXT, distance REAL)''')

# Insert data
cursor.execute("INSERT INTO routes VALUES (1, 'Route A', 5.2)")
conn.commit()
```

**Use Case for Your Project:**
Store user preferences, favorite routes, and offline data cache

### MySQL

MySQL is an open-source relational database management system known for its speed, reliability, and ease of use. It's one of the most popular databases for web applications and is part of the classic LAMP/LEMP stack.

**Characteristics:**
- **High Performance**: Optimized for speed with efficient query execution
- **Replication**: Master-slave and master-master replication for scalability
- **ACID Compliance**: InnoDB engine ensures data integrity
- **Storage Engines**: InnoDB (default, transactional), MyISAM (fast reads), Memory, etc.
- **Large Community**: Extensive documentation, tutorials, and third-party tools
- **Owned by Oracle**: Commercial support available

**Best For:**
- Web applications (WordPress, Drupal, Joomla)
- E-commerce platforms (Magento, PrestaShop)
- Content Management Systems
- Data warehousing and reporting
- Read-heavy applications with complex queries
- Applications requiring master-slave replication

**Key Features:**
- **Stored Procedures & Triggers**: Automate database logic
- **Full-Text Search**: Built-in text search capabilities
- **JSON Data Type**: Store and query JSON documents
- **Partitioning**: Split large tables for better performance
- **Geographic Data**: Spatial extensions for location-based queries
- **Foreign Key Constraints**: Enforce referential integrity

**Performance Optimizations:**
- Query caching for repeated queries
- Index optimization (B-tree, hash, full-text)
- Connection pooling
- Query profiling and optimization tools

**Example Usage:**
```sql
-- Create database
CREATE DATABASE transit_app;

-- Create table with indexes
CREATE TABLE bus_routes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    route_number VARCHAR(10) NOT NULL,
    start_point VARCHAR(100),
    end_point VARCHAR(100),
    distance DECIMAL(5,2),
    avg_duration INT,
    INDEX idx_route (route_number)
) ENGINE=InnoDB;

-- Geographic query
SELECT * FROM stops 
WHERE ST_Distance_Sphere(
    POINT(longitude, latitude),
    POINT(23.7275, 37.9838)  -- Athens coordinates
) < 1000;  -- Within 1km
```

**Use Case for Your Project:**
Main application database for user accounts, route history, preferences, and analytics

### PostgreSQL

PostgreSQL is an advanced, open-source object-relational database system with a strong emphasis on extensibility, standards compliance, and advanced features. It supports both SQL (relational) and JSON (non-relational) querying.

**Characteristics:**
- **Fully ACID Compliant**: Robust transaction support with strong data integrity
- **Extensible**: Custom data types, operators, functions, and procedural languages
- **Standards Compliant**: Adheres closely to SQL standards
- **Advanced Features**: CTEs, window functions, recursive queries, materialized views
- **JSON/JSONB Support**: Native JSON storage with indexing and querying
- **MVCC**: Multi-Version Concurrency Control for high concurrent access

**Best For:**
- Complex applications requiring advanced queries
- Data integrity critical applications (financial, healthcare, government)
- Geospatial applications (PostGIS extension)
- Applications with complex data relationships
- Analytics and data warehousing
- Applications requiring custom data types or logic
- Microservices needing sophisticated database features

**Advanced Features:**
- **Full-Text Search**: Multi-language support with ranking and highlighting
- **Foreign Data Wrappers**: Query external databases, APIs, files as tables
- **Table Inheritance**: Create hierarchical table structures
- **Array Data Types**: Store arrays directly in columns
- **Range Types**: Store and query ranges (dates, integers, etc.)
- **Common Table Expressions**: Recursive and non-recursive CTEs
- **Trigger Functions**: Complex event-driven logic

**Popular Extensions:**
- **PostGIS**: Geographic objects, spatial indexing, and routing
- **TimescaleDB**: Time-series data optimization and compression
- **pg_trgm**: Fuzzy string matching and similarity search
- **pgcrypto**: Cryptographic functions
- **pg_stat_statements**: Query performance tracking

**Example Usage:**
```sql
-- Create table with advanced types
CREATE TABLE user_locations (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL,
    location GEOGRAPHY(POINT, 4326),  -- PostGIS type
    visited_at TIMESTAMP DEFAULT NOW(),
    preferences JSONB,  -- Store flexible user settings
    favorite_routes INT[]  -- Array of route IDs
);

-- Create spatial index
CREATE INDEX idx_location ON user_locations USING GIST(location);

-- Find nearby users within 500m
SELECT user_id, 
       ST_Distance(location, ST_MakePoint(23.7275, 37.9838)::geography) as distance
FROM user_locations
WHERE ST_DWithin(
    location, 
    ST_MakePoint(23.7275, 37.9838)::geography,
    500
)
ORDER BY distance;

-- Query JSONB data
SELECT * FROM user_locations
WHERE preferences->>'theme' = 'dark'
  AND preferences->'notifications'->>'enabled' = 'true';
```

**Performance Features:**
- Parallel query execution (parallel sequential scan, join, aggregation)
- Sophisticated query planner and optimizer
- Multiple indexing methods (B-tree, Hash, GiST, SP-GiST, GIN, BRIN)
- Just-In-Time (JIT) compilation for query execution

**Use Case for Your Project:**
Perfect for storing route data with geographic information, complex user analytics, and real-time location tracking with PostGIS

### DuckDB

DuckDB is an in-process SQL OLAP (Online Analytical Processing) database management system designed for analytical query workloads. Often called "SQLite for analytics," it excels at processing and analyzing large datasets quickly with minimal setup.

**Characteristics:**
- **Embedded**: Runs in-process within applications, no server required
- **Columnar Storage**: Optimized for analytical queries and aggregations
- **Vectorized Execution**: Processes data in batches using SIMD for extreme speed
- **Zero Dependencies**: Self-contained library, single file database
- **SQL Compatible**: Standard SQL:2016 with analytical extensions
- **MIT Licensed**: Free and open-source

**Best For:**
- Data analysis and exploration (Jupyter notebooks, data science)
- ETL (Extract, Transform, Load) pipelines
- BI tools and dashboards
- Processing CSV, Parquet, JSON files directly
- Replacing pandas for larger-than-memory datasets
- Data warehousing on a single machine
- Embedded analytics in applications
- Fast prototyping and data science workflows

**Key Features:**
- **Direct File Queries**: Query Parquet, CSV, JSON without importing
- **Parallel Processing**: Multi-threaded query execution across CPU cores
- **Window Functions**: Advanced analytical operations (RANK, LAG, LEAD)
- **CTEs and Recursive Queries**: Complex data transformations
- **Out-of-Core Processing**: Handle datasets larger than available RAM
- **Integration**: Python (pandas), R, Node.js, Java, Rust bindings

**Performance Advantages:**
- 10-100x faster than SQLite for analytical queries
- Comparable to or faster than Spark for single-machine workloads
- Efficient compression (lightweight, dictionary, RLE)
- Smart query optimization and data skipping
- No network overhead (unlike client-server databases)

**Example Usage:**
```python
import duckdb

# Query a large Parquet file directly (no import needed)
result = duckdb.query("""
    SELECT route_id, 
           AVG(travel_time) as avg_time,
           COUNT(*) as trip_count
    FROM 'athens_transit_data.parquet'
    WHERE date >= '2025-01-01'
    GROUP BY route_id
    ORDER BY avg_time DESC
    LIMIT 10
""").to_df()  # Returns pandas DataFrame

# Join multiple files
duckdb.query("""
    SELECT r.route_name, s.stop_name, COUNT(*) as frequency
    FROM 'routes/*.parquet' r
    JOIN 'stops/*.csv' s ON r.stop_id = s.id
    GROUP BY r.route_name, s.stop_name
""")

# Connect to persistent database
con = duckdb.connect('analytics.duckdb')
con.execute("CREATE TABLE results AS SELECT * FROM 'data.csv'")
```

**Advanced Analytics:**
```sql
-- Window functions for time-series analysis
SELECT 
    route_id,
    timestamp,
    passenger_count,
    AVG(passenger_count) OVER (
        PARTITION BY route_id 
        ORDER BY timestamp 
        ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
    ) as moving_avg
FROM ridership_data;

-- Complex aggregations
SELECT 
    route_id,
    APPROX_QUANTILE(travel_time, 0.5) as median_time,
    APPROX_QUANTILE(travel_time, 0.95) as p95_time
FROM trips
GROUP BY route_id;
```

**Use Case for Your Project:**
- Analyze large transit datasets (OASA historical data)
- Generate reports on route efficiency and passenger patterns
- Process and aggregate real-time data streams
- Create pollution impact models from combined transit/traffic data
- Build ML features from historical routing data
- Fast ad-hoc queries during development