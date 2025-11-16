# backend/main.py - ΟΛΟΚΛΗΡΩΜΕΝΟΣ ΚΩΔΙΚΑΣ - UNIFIED API

from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
import googlemaps
from datetime import datetime, timedelta
import pytz
import asyncio
import aiohttp
import requests
import os
import time
import math
import traceback
from contextlib import asynccontextmanager
from concurrent.futures import ThreadPoolExecutor
import sys
from dotenv import load_dotenv

# Load environment variables from root .env file
load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

# Import AI Agent
sys.path.append(os.path.join(os.path.dirname(__file__), 'AI_SLOP'))
try:
    from AGENT.agent import create_agent
    AI_AGENT_AVAILABLE = True
    print("✅ AI Agent imported successfully")
except Exception as e:
    print(f"⚠️ AI Agent not available: {e}")
    AI_AGENT_AVAILABLE = False

# ==================== ΑΣΦΑΛΕΙΑ: API KEY ====================
GOOGLE_MAPS_API_KEY = os.getenv("GOOGLE_MAPS_API_KEY")
if not GOOGLE_MAPS_API_KEY:
    print("❌ CRITICAL ERROR: GOOGLE_MAPS_API_KEY environment variable not set!")
    
gmaps = googlemaps.Client(key=GOOGLE_MAPS_API_KEY)

# OASA API Base
OASA_API_BASE = "http://telematics.oasa.gr/api/"

# ==================== ΔΙΟΡΘΩΣΗ v6: HEADERS ====================
# Headers για να μοιάζει το request με browser
# και να αποφύγουμε το blocking από το API του ΟΑΣΑ
BROWSER_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'en-US,en;q=0.9',
}
# ============================================================

# ==================== OASA CACHE ====================
OASA_ROUTES_CACHE = {
    'data': [],
    'lookup_line_to_route': {}, 
    'lookup_route_to_line': {}, 
    'lookup_line_to_linecode': {},
    'last_fetched': 0,
    'cache_ttl': 86400  # 24 ώρες
}
# ==========================================================

# ==================== ASYNC HTTP SESSION ====================
aiohttp_session = None

async def get_aiohttp_session():
    global aiohttp_session
    if aiohttp_session is None or aiohttp_session.closed:
        timeout = aiohttp.ClientTimeout(total=10)
        connector = aiohttp.TCPConnector(limit=50, limit_per_host=20)
        aiohttp_session = aiohttp.ClientSession(
            timeout=timeout,
            connector=connector,
            headers=BROWSER_HEADERS
        )
    return aiohttp_session

async def close_aiohttp_session():
    global aiohttp_session
    if aiohttp_session and not aiohttp_session.closed:
        await aiohttp_session.close()
# ==========================================================

# ==================== AI AGENT INITIALIZATION ====================
ai_agent = None
if AI_AGENT_AVAILABLE:
    try:
        ai_agent = create_agent()
        print("✅ AI Agent initialized successfully")
    except Exception as e:
        print(f"⚠️ Could not initialize AI Agent: {e}")
# ================================================================

# ==================== LIFESPAN ====================
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("🚀 Server starting up, pre-fetching OASA routes...")
    await get_aiohttp_session()
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, oasa_get_routes, True)
    print("✅ OASA routes pre-fetched and cached.")
    
    yield
    
    print("🌙 Server shutting down.")
    await close_aiohttp_session()
# ==========================================================

app = FastAPI(
    title="Unified Backend API - Routes & AI",
    description="Combined API for route optimization (Google Maps + OASA) and AI-powered information gathering",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== MODELS ====================
class Location(BaseModel):
    name: str
    address: str
    lat: Optional[float] = None
    lng: Optional[float] = None

class RouteRequest(BaseModel):
    start_location: Location
    destinations: List[Location]
    arrival_time: Optional[str] = None
    departure_time: Optional[str] = None
    mode: Optional[str] = "transit"

class TransitStep(BaseModel):
    step_number: int
    instruction: str
    travel_mode: str
    duration: int
    duration_text: str
    distance: int
    distance_text: str
    start_location: dict
    end_location: dict
    transit_details: Optional[dict] = None
    oasa_real_time: Optional[dict] = None

class RouteResponse(BaseModel):
    optimized_order: List[str]
    total_duration: int
    total_distance: float
    departure_time: str
    arrival_time: str
    overall_eta: str
    steps: List[TransitStep]
    summary: str
    alternative_routes_checked: int
    route_description: str
    uses_real_time_oasa: bool

# ==================== AI AGENT MODELS ====================
class AIQueryRequest(BaseModel):
    """Request model for AI information queries."""
    query: str = Field(..., description="The user's query text", min_length=1)
    location: Optional[str] = Field(None, description="Optional location context")
    date: Optional[str] = Field(None, description="Optional date in ISO format")
    additional_context: Optional[Dict[str, Any]] = Field(None, description="Any additional context")

class AIQueryResponse(BaseModel):
    """Response model for AI information queries."""
    status: str = Field(..., description="Status of the query (success/error)")
    query: str = Field(..., description="The original query")
    response: str = Field(..., description="The AI agent's response")
    tool_calls: list = Field(default=[], description="List of tools that were called")
    timestamp: str = Field(..., description="Timestamp of the response")
    error: Optional[str] = Field(None, description="Error message if status is error")

# ==================== OASA API FUNCTIONS ====================

def oasa_get_routes(force_refresh: bool = False):
    """Παίρνει όλες τις διαδρομές, με βελτιωμένο error logging."""
    global OASA_ROUTES_CACHE
    
    now = time.time()
    if not force_refresh and (now - OASA_ROUTES_CACHE['last_fetched'] < OASA_ROUTES_CACHE['cache_ttl']):
        print("✅ DEBUG: Using cached OASA routes")
        return OASA_ROUTES_CACHE['data']

    print("🔄 DEBUG: Refreshing OASA routes cache...")
    try:
        url = f"{OASA_API_BASE}?act=webGetRoutes"
        # ========== ΔΙΟΡΘΩΣΗ v6 ==========
        response = requests.post(url, headers=BROWSER_HEADERS, timeout=10)
        # ==================================
        
        if response.status_code == 200:
            data = response.json()
            if data:
                print(f"✅ DEBUG: Fetched {len(data)} routes. Rebuilding cache...")
                OASA_ROUTES_CACHE['data'] = data
                OASA_ROUTES_CACHE['last_fetched'] = now
                OASA_ROUTES_CACHE['lookup_line_to_route'] = {}
                OASA_ROUTES_CACHE['lookup_route_to_line'] = {}
                OASA_ROUTES_CACHE['lookup_line_to_linecode'] = {}
                
                for route in data:
                    line_id = route.get('LineID', '').upper()
                    route_code = route.get('RouteCode')
                    line_code = route.get('LineCode')
                    if not line_id or not route_code:
                        continue
                    OASA_ROUTES_CACHE['lookup_route_to_line'][route_code] = line_id
                    if line_id not in OASA_ROUTES_CACHE['lookup_line_to_route']:
                        OASA_ROUTES_CACHE['lookup_line_to_route'][line_id] = []
                    OASA_ROUTES_CACHE['lookup_line_to_route'][line_id].append(route_code)
                    if line_id not in OASA_ROUTES_CACHE['lookup_line_to_linecode']:
                        OASA_ROUTES_CACHE['lookup_line_to_linecode'][line_id] = line_code
                        
                print("✅ DEBUG: OASA Cache rebuild complete.")
                return data
            else:
                print("❌ DEBUG: Fetched routes but data is empty.")
        else:
            print(f"❌ DEBUG: Bad status code: {response.status_code}")
            print(f"❌ DEBUG: Response text: {response.text[:200]}")
            
    except Exception as e:
        print(f"❌ Error fetching OASA routes: {e}")
        traceback.print_exc()

    print("⚠️ DEBUG: Returning old/empty cache due to fetch failure.")
    return OASA_ROUTES_CACHE['data']

def oasa_get_stops_for_route(route_code: str):
    """Παίρνει τις στάσεις μιας διαδρομής"""
    try:
        url = f"{OASA_API_BASE}?act=webGetStops&p1={route_code}"
        print(f"🔍 DEBUG: Fetching stops from: {url}")
        # ========== ΔΙΟΡΘΩΣΗ v6 ==========
        response = requests.post(url, headers=BROWSER_HEADERS, timeout=10)
        # ==================================
        if response.status_code == 200:
            data = response.json()
            print(f"✅ DEBUG: Got {len(data) if data else 0} stops for route {route_code}")
            return data if data else []
        else:
            print(f"❌ DEBUG: Bad status code: {response.status_code}")
    except Exception as e:
        print(f"❌ Error fetching stops for route {route_code}: {e}")
    return []

def oasa_get_stop_arrivals(stop_code: str):
    """Παίρνει τις επόμενες αναχωρήσεις για μια στάση"""
    try:
        url = f"{OASA_API_BASE}?act=getStopArrivals&p1={stop_code}"
        print(f"🔍 DEBUG: Fetching arrivals from: {url}")
        # ========== ΔΙΟΡΘΩΣΗ v6 ==========
        response = requests.post(url, headers=BROWSER_HEADERS, timeout=10)
        # ==================================
        if response.status_code == 200:
            arrivals = response.json()
            print(f"✅ DEBUG: OASA arrivals for stop {stop_code}: {len(arrivals) if arrivals else 0} results")
            if arrivals and len(arrivals) > 0:
                print(f"🔍 DEBUG: First arrival sample: {arrivals[0]}")
            return arrivals if arrivals else []
        else:
            print(f"❌ DEBUG: Bad status code: {response.status_code}")
            print(f"❌ DEBUG: Response text: {response.text[:200]}")
    except Exception as e:
        print(f"❌ Error fetching arrivals for stop {stop_code}: {e}")
    return []

def oasa_get_closest_stops(lat: float, lng: float):
    """Βρίσκει τις πιο κοντινές στάσεις"""
    try:
        url = f"{OASA_API_BASE}?act=getClosestStops&p1={lng}&p2={lat}"
        print(f"🔍 DEBUG: Fetching closest stops from: {url}")
        print(f"🔍 DEBUG: Coordinates: lat={lat}, lng={lng}")
        # ========== ΔΙΟΡΘΩΣΗ v6 ==========
        response = requests.post(url, headers=BROWSER_HEADERS, timeout=10)
        # ==================================
        if response.status_code == 200:
            data = response.json()
            print(f"✅ DEBUG: Got {len(data) if data else 0} closest stops")
            if data and len(data) > 0:
                print(f"🔍 DEBUG: API's 'First stop': {data[0]}")
            return data if data else []
        else:
            print(f"❌ DEBUG: Bad status code: {response.status_code}")
            print(f"❌ DEBUG: Response text: {response.text[:200]}")
    except Exception as e:
        print(f"❌ Error fetching closest stops: {e}")
    return []

def oasa_get_static_schedule(line_id_name: str):
    """Παίρνει το ΣΤΑΘΕΡΟ, προγραμματισμένο ωράριο (όχι real-time)"""
    global OASA_ROUTES_CACHE
    if not OASA_ROUTES_CACHE['data']:
        print("⚠️ DEBUG: Cache empty, fetching routes first...")
        oasa_get_routes(force_refresh=True)
    
    normalized_line = line_id_name.replace('Α', 'A').replace('Β', 'B').upper()
    line_code = OASA_ROUTES_CACHE['lookup_line_to_linecode'].get(normalized_line)
    
    if not line_code:
        print(f"❌ DEBUG: Could not find LineCode for LineID: {normalized_line}")
        return None
    
    print(f"🔍 DEBUG: Found LineCode {line_code} for {normalized_line}. Fetching schedule...")
    try:
        url = f"{OASA_API_BASE}?act=getDailySchedule&p1={line_code}"
        # ========== ΔΙΟΡΘΩΣΗ v6 ==========
        response = requests.post(url, headers=BROWSER_HEADERS, timeout=10)
        # ==================================
        if response.status_code == 200:
            data = response.json()
            print(f"✅ DEBUG: Got static schedule for {normalized_line} ({line_code})")
            return data
        else:
            print(f"❌ DEBUG: Bad status code for schedule: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error fetching static schedule: {e}")
        return None

# ==================== ASYNC OASA API FUNCTIONS ====================

async def oasa_get_closest_stops_async(lat: float, lng: float):
    """Async: Βρίσκει τις πιο κοντινές στάσεις"""
    try:
        url = f"{OASA_API_BASE}?act=getClosestStops&p1={lng}&p2={lat}"
        session = await get_aiohttp_session()
        async with session.post(url) as response:
            if response.status == 200:
                data = await response.json()
                return data if data else []
    except Exception as e:
        print(f"❌ Error fetching closest stops: {e}")
    return []

async def oasa_get_stop_arrivals_async(stop_code: str):
    """Async: Παίρνει τις επόμενες αναχωρήσεις για μια στάση"""
    try:
        url = f"{OASA_API_BASE}?act=getStopArrivals&p1={stop_code}"
        session = await get_aiohttp_session()
        async with session.post(url) as response:
            if response.status == 200:
                arrivals = await response.json()
                return arrivals if arrivals else []
    except Exception as e:
        print(f"❌ Error fetching arrivals for stop {stop_code}: {e}")
    return []

async def find_oasa_stop_for_location_async(lat: float, lng: float):
    """Async: Βρίσκει το ΟΑΣΑ stop code"""
    all_stops = await oasa_get_closest_stops_async(lat, lng)
    
    if not all_stops:
        return None

    best_stop = None
    min_actual_distance = float('inf')

    for stop in all_stops:
        try:
            stop_lat_str = stop.get('StopLat')
            stop_lng_str = stop.get('StopLng')
            
            if not stop_lat_str or not stop_lng_str:
                continue
                
            stop_lat = float(stop_lat_str)
            stop_lng = float(stop_lng_str)
            
            actual_distance = calculate_haversine_distance(lat, lng, stop_lat, stop_lng)
            
            if actual_distance < min_actual_distance:
                min_actual_distance = actual_distance
                best_stop = stop
        except (ValueError, TypeError):
            continue

    MAX_ACCEPTABLE_DISTANCE_METERS = 500
    
    if best_stop and min_actual_distance <= MAX_ACCEPTABLE_DISTANCE_METERS:
        return {
            'stop_code': best_stop.get('StopCode'),
            'stop_name': best_stop.get('StopDescr', ''),
            'distance': min_actual_distance
        }
    
    return None

async def match_google_route_to_oasa_async(line_short_name: str, stop_lat: float, stop_lng: float):
    """Async: Ταιριάζει γραμμή Google Maps με ΟΑΣΑ"""
    global OASA_ROUTES_CACHE
    
    stop_info = await find_oasa_stop_for_location_async(stop_lat, stop_lng)
    
    if not stop_info:
        return None
    
    stop_code = stop_info['stop_code']
    arrivals = await oasa_get_stop_arrivals_async(stop_code)
    
    if not arrivals:
        return None
        
    normalized_line = line_short_name.replace('Α', 'A').replace('Β', 'B').upper()
    matching_arrivals = []
    
    lookup = OASA_ROUTES_CACHE['lookup_route_to_line']
    
    for arrival in arrivals:
        route_code = arrival.get('route_code', '')
        line_id_from_cache = lookup.get(route_code)
        
        if line_id_from_cache and (normalized_line == line_id_from_cache):
            matching_arrivals.append(arrival)

    if not matching_arrivals:
        matching_arrivals = [arr for arr in arrivals if arr.get('btime2', '--') not in ['--', '']]
        matching_arrivals = matching_arrivals[:3]
    
    return {
        'stop_code': stop_code,
        'stop_name': stop_info['stop_name'],
        'arrivals': matching_arrivals
    }

async def enrich_step_with_oasa_async(step: dict, current_time: datetime):
    """Async: Εμπλουτίζει ένα step με ΟΑΣΑ real-time data"""
    
    if step['travel_mode'] != 'TRANSIT':
        return step
    
    transit = step.get('transit_details')
    if not transit:
        return step
    
    line_short_name = transit['line'].get('short_name', '')
    dep_stop = transit['departure_stop']
    
    oasa_data = await match_google_route_to_oasa_async(
        line_short_name,
        dep_stop['location']['lat'],
        dep_stop['location']['lng']
    )
    
    if oasa_data and oasa_data['arrivals']:
        arrivals = oasa_data['arrivals']
        
        next_arrival = None
        for arr in arrivals:
            btime = arr.get('btime2', '')
            if btime and btime != '--' and btime.isdigit():
                next_arrival = arr
                break
        
        if not next_arrival:
            return step
        
        minutes_until = int(next_arrival['btime2'])
        actual_departure = current_time + timedelta(minutes=minutes_until)
        
        step['oasa_real_time'] = {
            'stop_code': oasa_data['stop_code'],
            'stop_name': oasa_data['stop_name'],
            'minutes_until_departure': minutes_until,
            'actual_departure_time': actual_departure.strftime('%H:%M'),
            'vehicle_id': next_arrival.get('veh_code', 'N/A'),
            'route_code': next_arrival.get('route_code', ''),
            'all_upcoming': [
                {
                    'minutes': arr.get('btime2', 'N/A'),
                    'vehicle': arr.get('veh_code', 'N/A')
                }
                for arr in arrivals[:3] if arr.get('btime2', '--') != '--'
            ]
        }
        
        step['instruction'] = (
            f"🚌 {transit['line']['vehicle']} {line_short_name} - "
            f"Αναχωρεί σε {minutes_until} λεπτά ({actual_departure.strftime('%H:%M')})"
        )
        
        transit['departure_time'] = actual_departure.strftime('%H:%M')
        transit['oasa_verified'] = True
    
    return step

def calculate_haversine_distance(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Υπολογίζει την απόσταση Haversine μεταξύ δύο σημείων σε μέτρα."""
    R = 6371000  # Ακτίνα Γης σε μέτρα
    
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    delta_phi = math.radians(lat2 - lat1)
    delta_lambda = math.radians(lng2 - lng1)
    
    a = math.sin(delta_phi / 2)**2 + \
        math.cos(phi1) * math.cos(phi2) * \
        math.sin(delta_lambda / 2)**2
        
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    
    distance = R * c
    return distance

def find_oasa_stop_for_location(lat: float, lng: float, stop_name: str = ""):
    """
    (v4) Βρίσκει το ΟΑΣΑ stop code, υπολογίζοντας χειροκίνητα την απόσταση
    ΚΑΙ απορρίπτοντας στάσεις που είναι πολύ μακριά.
    """
    
    print(f"\n🔍 DEBUG: Finding OASA stop for location: lat={lat}, lng={lng}, name={stop_name}")
    
    all_stops = oasa_get_closest_stops(lat, lng)
    
    if not all_stops:
        print(f"❌ DEBUG: No stops found from OASA API")
        return None

    best_stop = None
    min_actual_distance = float('inf')

    for stop in all_stops:
        try:
            stop_lat_str = stop.get('StopLat')
            stop_lng_str = stop.get('StopLng')
            
            if not stop_lat_str or not stop_lng_str:
                continue
                
            stop_lat = float(stop_lat_str)
            stop_lng = float(stop_lng_str)
            
            actual_distance = calculate_haversine_distance(lat, lng, stop_lat, stop_lng)
            
            if actual_distance < min_actual_distance:
                min_actual_distance = actual_distance
                best_stop = stop
        
        except (ValueError, TypeError) as e:
            print(f"⚠️ DEBUG: Skipping invalid stop data: {stop}, Error: {e}")
            continue

    MAX_ACCEPTABLE_DISTANCE_METERS = 500 # 500 μέτρα
    
    if best_stop and min_actual_distance <= MAX_ACCEPTABLE_DISTANCE_METERS:
        result = {
            'stop_code': best_stop.get('StopCode'),
            'stop_name': best_stop.get('StopDescr', ''),
            'distance': min_actual_distance
        }
        print(f"✅ DEBUG: Found *ACTUAL* closest stop: {result['stop_name']} ({result['stop_code']}) at {min_actual_distance:.2f} meters")
        return result

    if best_stop:
        print(f"❌ DEBUG: Rejected closest stop '{best_stop.get('StopDescr')}' because it's too far: {min_actual_distance:.2f}m (Limit: {MAX_ACCEPTABLE_DISTANCE_METERS}m)")
    else:
        print(f"❌ DEBUG: No valid stops found after manual checking")
    
    return None


def match_google_route_to_oasa(line_short_name: str, stop_lat: float, stop_lng: float):
    """Ταιριάζει γραμμή Google Maps με ΟΑΣΑ χρησιμοποιώντας το CACHE."""
    global OASA_ROUTES_CACHE
    print(f"\n🔍 DEBUG: Matching Google route to OASA (using cache)")
    print(f"🔍 DEBUG: Line: {line_short_name}, Stop coords: {stop_lat}, {stop_lng}")
    
    stop_info = find_oasa_stop_for_location(stop_lat, stop_lng)
    
    if not stop_info:
        print(f"❌ No ACCEPTABLE OASA stop found near {stop_lat}, {stop_lng}")
        return None
    
    stop_code = stop_info['stop_code']
    print(f"✅ Found OASA stop: {stop_info['stop_name']} ({stop_code})")
    
    arrivals = oasa_get_stop_arrivals(stop_code)
    
    if not arrivals:
        print(f"❌ No arrivals for stop {stop_code}")
        return None
        
    normalized_line = line_short_name.replace('Α', 'A').replace('Β', 'B').upper()
    print(f"🔍 DEBUG: Normalized line name: {normalized_line}")
    
    matching_arrivals = []
    
    lookup = OASA_ROUTES_CACHE['lookup_route_to_line']
    if not lookup:
        print("❌ CRITICAL: OASA cache is empty! Fetching routes...")
        oasa_get_routes(force_refresh=True)
        lookup = OASA_ROUTES_CACHE['lookup_route_to_line']
        if not lookup:
            print("❌ CRITICAL: OASA cache still empty! Aborting match.")
            return None

    for arrival in arrivals:
        route_code = arrival.get('route_code', '')
        line_id_from_cache = lookup.get(route_code)
        
        if line_id_from_cache and (normalized_line == line_id_from_cache):
            print(f"✅ DEBUG: Match found via cache! {route_code} is {line_id_from_cache}")
            matching_arrivals.append(arrival)

    if not matching_arrivals:
        print(f"⚠️ DEBUG: No exact line match for {normalized_line} on stop {stop_code}. Using first 3 arrivals.")
        matching_arrivals = [arr for arr in arrivals if arr.get('btime2', '--') not in ['--', '']]
        matching_arrivals = matching_arrivals[:3]
    
    result = {
        'stop_code': stop_code,
        'stop_name': stop_info['stop_name'],
        'arrivals': matching_arrivals
    }
    print(f"✅ DEBUG: Returning {len(matching_arrivals)} arrivals for stop {stop_code}")
    return result

def enrich_step_with_oasa(step: dict, current_time: datetime):
    """Εμπλουτίζει ένα step με ΟΑΣΑ real-time data"""
    
    print(f"\n{'='*60}")
    print(f"🔍 DEBUG: Enriching step {step['step_number']}")
    print(f"🔍 DEBUG: Travel mode: {step['travel_mode']}")
    
    if step['travel_mode'] != 'TRANSIT':
        print(f"⏩ DEBUG: Skipping non-transit step")
        return step
    
    transit = step.get('transit_details')
    if not transit:
        print(f"❌ DEBUG: No transit details found")
        return step
    
    line_short_name = transit['line'].get('short_name', '')
    dep_stop = transit['departure_stop']
    
    print(f"🔍 DEBUG: Line: {line_short_name}")
    print(f"🔍 DEBUG: Departure stop: {dep_stop['name']}")
    print(f"🔍 DEBUG: Stop location: {dep_stop['location']}")
    
    oasa_data = match_google_route_to_oasa(
        line_short_name,
        dep_stop['location']['lat'],
        dep_stop['location']['lng']
    )
    
    if oasa_data and oasa_data['arrivals']:
        print(f"✅ DEBUG: Got OASA data with {len(oasa_data['arrivals'])} arrivals")
        arrivals = oasa_data['arrivals']
        
        next_arrival = None
        for arr in arrivals:
            btime = arr.get('btime2', '')
            if btime and btime != '--' and btime.isdigit():
                next_arrival = arr
                break
        
        if not next_arrival:
            print(f"⚠️ No valid btime2 found in arrivals: {arrivals}")
            return step

        print(f"🔍 DEBUG: Next arrival data: {next_arrival}")
        
        minutes_until = int(next_arrival['btime2'])
        actual_departure = current_time + timedelta(minutes=minutes_until)
        
        step['oasa_real_time'] = {
            'stop_code': oasa_data['stop_code'],
            'stop_name': oasa_data['stop_name'],
            'minutes_until_departure': minutes_until,
            'actual_departure_time': actual_departure.strftime('%H:%M'),
            'vehicle_id': next_arrival.get('veh_code', 'N/A'),
            'route_code': next_arrival.get('route_code', ''),
            'all_upcoming': [
                {
                    'minutes': arr.get('btime2', 'N/A'),
                    'vehicle': arr.get('veh_code', 'N/A')
                }
                for arr in arrivals[:3] if arr.get('btime2', '--') != '--'
            ]
        }
        
        step['instruction'] = (
            f"🚌 {transit['line']['vehicle']} {line_short_name} - "
            f"Αναχωρεί σε {minutes_until} λεπτά ({actual_departure.strftime('%H:%M')})"
        )
        
        transit['departure_time'] = actual_departure.strftime('%H:%M')
        transit['oasa_verified'] = True
        
        print(f"✅ OASA data added: Departs in {minutes_until} min at {actual_departure.strftime('%H:%M')}")

    else:
        print(f"❌ No OASA data found (stop match failed or no arrivals)")
    
    print(f"{'='*60}\n")
    return step

# ==================== GOOGLE MAPS FUNCTIONS ====================

def geocode_location(location: Location):
    """Μετατρέπει διεύθυνση σε συντεταγμένες"""
    if location.lat and location.lng:
        return location.lat, location.lng
    
    result = gmaps.geocode(location.address)
    if result:
        lat = result[0]['geometry']['location']['lat']
        lng = result[0]['geometry']['location']['lng']
        return lat, lng
    return None, None

def parse_transit_step(step, step_number):
    """Μετατρέπει Google Maps step σε δομημένο format"""
    
    print(f"\n🔍 DEBUG parse_transit_step: Step {step_number}")
    
    base_step = {
        'step_number': step_number,
        'instruction': step.get('html_instructions', '').replace('<b>', '').replace('</b>', '').replace('<div>', ' ').replace('</div>', ''),
        'travel_mode': step['travel_mode'],
        'duration': step['duration']['value'],
        'duration_text': step['duration']['text'],
        'distance': step['distance']['value'],
        'distance_text': step['distance']['text'],
        'start_location': {
            'lat': step['start_location']['lat'],
            'lng': step['start_location']['lng']
        },
        'end_location': {
            'lat': step['end_location']['lat'],
            'lng': step['end_location']['lng']
        },
        'polyline': {
            'points': step.get('polyline', {}).get('points', '')
        }
    }
    
    if step['travel_mode'] == 'TRANSIT':
        transit = step.get('transit_details', {})
        vehicle_type = transit['line']['vehicle']['name']
        
        dep_time = transit.get('departure_time', {})
        arr_time = transit.get('arrival_time', {})
        
        dep_text = dep_time.get('text', '')
        arr_text = arr_time.get('text', '')
        dep_value = dep_time.get('value', 0)
        arr_value = arr_time.get('value', 0)

        athens_tz = pytz.timezone('Europe/Athens')
        if dep_value:
            dep_datetime = datetime.fromtimestamp(dep_value, tz=pytz.UTC).astimezone(athens_tz)
            dep_text = dep_datetime.strftime('%H:%M')
        
        if arr_value:
            arr_datetime = datetime.fromtimestamp(arr_value, tz=pytz.UTC).astimezone(athens_tz)
            arr_text = arr_datetime.strftime('%H:%M')
        
        base_step['transit_details'] = {
            'line': {
                'name': transit['line'].get('name', ''),
                'short_name': transit['line'].get('short_name', ''),
                'vehicle': vehicle_type,
                'color': transit['line'].get('color', ''),
                'icon': transit['line'].get('icon', '')
            },
            'departure_stop': {
                'name': transit['departure_stop']['name'],
                'location': {
                    'lat': transit['departure_stop']['location']['lat'],
                    'lng': transit['departure_stop']['location']['lng']
                }
            },
            'arrival_stop': {
                'name': transit['arrival_stop']['name'],
                'location': {
                    'lat': transit['arrival_stop']['location']['lat'],
                    'lng': transit['arrival_stop']['location']['lng']
                }
            },
            'num_stops': transit.get('num_stops', 0),
            'headsign': transit.get('headsign', ''),
            'departure_time': dep_text,
            'arrival_time': arr_text,
            'departure_timestamp': dep_value,
            'arrival_timestamp': arr_value
        }
    
    return base_step

def get_route_description(steps: List[dict]) -> str:
    """Δημιουργεί περιγραφή διαδρομής"""
    transit_lines = []
    for step in steps:
        if step['travel_mode'] == 'TRANSIT' and step.get('transit_details'):
            line = step['transit_details']['line']['short_name']
            if line:
                transit_lines.append(line)
    return " → ".join(transit_lines) if transit_lines else "Walking only"

def score_route(route_data: dict) -> float:
    """Scoring system για διαδρομές"""
    duration = route_data['duration']
    steps = route_data['steps']
    score = duration
    
    num_transfers = sum(1 for s in steps if s['travel_mode'] == 'TRANSIT') - 1
    score += num_transfers * 180
    
    for step in steps:
        if step['travel_mode'] == 'TRANSIT':
            vehicle = step['transit_details']['line']['vehicle'].lower()
            if 'subway' in vehicle or 'metro' in vehicle:
                score -= 500
            elif 'train' in vehicle:
                score -= 400
            elif 'tram' in vehicle:
                score -= 200
            elif 'trolleybus' in vehicle:
                score += 100
    
    total_walking = sum(s['duration'] for s in steps if s['travel_mode'] == 'WALKING')
    if total_walking > 600:
        score += (total_walking - 600) * 0.5
    
    return score

async def get_all_transit_alternatives_async(origin, destination, departure_time=None, time_window_minutes=60):
    """Παίρνει ΟΛΕΣ τις εναλλακτικές διαδρομές - ASYNC με concurrent requests"""
    all_routes = []
    
    if not departure_time:
        departure_time = datetime.now()
    
    print(f"\n🔍 DEBUG get_all_transit_alternatives_async:")
    print(f"🔍 DEBUG: Origin: {origin}")
    print(f"🔍 DEBUG: Destination: {destination}")
    print(f"⚡ Using CONCURRENT requests for better performance")
    
    # Prepare all time offsets
    time_offsets = list(range(0, time_window_minutes, 10))  # Reduced from every 3 min to every 10 min
    
    # Use ThreadPoolExecutor for concurrent Google Maps API calls
    def fetch_directions(offset):
        try:
            test_time = departure_time + timedelta(minutes=offset)
            print(f"\n--- Testing offset {offset} min: {test_time} ---")
            
            directions = gmaps.directions(
                origin,
                destination,
                mode="transit",
                departure_time=test_time,
                transit_mode=["bus", "subway", "train", "tram"],
                transit_routing_preference="fewer_transfers",
                alternatives=True
            )
            return (offset, directions)
        except Exception as e:
            print(f"❌ Error at offset {offset}: {e}")
            return (offset, None)
    
    # Execute all requests concurrently
    loop = asyncio.get_event_loop()
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [loop.run_in_executor(executor, fetch_directions, offset) for offset in time_offsets]
        results = await asyncio.gather(*futures)
    
    # Process results
    for offset, directions in results:
        try:
            test_time = departure_time + timedelta(minutes=offset)
            
            if directions:
                print(f"✅ Got {len(directions)} route(s) from Google Maps at offset {offset}")
                for idx, route in enumerate(directions):
                    leg = route['legs'][0]
                    steps = []
                    for step_idx, step in enumerate(leg['steps'], 1):
                        steps.append(parse_transit_step(step, step_idx))
                    
                    dep_timestamp = leg.get('departure_time', {}).get('value', test_time.timestamp())
                    arr_timestamp = leg.get('arrival_time', {}).get('value', 0)
                    
                    athens_tz = pytz.timezone('Europe/Athens')
                    dep_text = leg.get('departure_time', {}).get('text', '')
                    arr_text = leg.get('arrival_time', {}).get('text', '')
                    
                    if dep_timestamp:
                        dep_dt = datetime.fromtimestamp(dep_timestamp, tz=pytz.UTC).astimezone(athens_tz)
                        dep_text = dep_dt.strftime('%H:%M')
                    
                    # ================== ΔΙΟΡΘΩΣΗ (v5) ==================
                    if arr_timestamp:
                        arr_dt = datetime.fromtimestamp(arr_timestamp, tz=pytz.UTC).astimezone(athens_tz)
                        arr_text = arr_dt.strftime('%H:%M')
                    # ==================================================

                    route_data = {
                        'duration': leg['duration']['value'],
                        'distance': leg['distance']['value'],
                        'duration_text': leg['duration']['text'],
                        'distance_text': leg['distance']['text'],
                        'start_address': leg['start_address'],
                        'end_address': leg['end_address'],
                        'departure_time': dep_text,
                        'arrival_time': arr_text,
                        'departure_timestamp': dep_timestamp,
                        'arrival_timestamp': arr_timestamp,
                        'steps': steps
                    }
                    
                    route_signature = get_route_description(steps) + str(route_data['departure_time'])
                    
                    if not any(get_route_description(r['steps']) + str(r['departure_time']) == route_signature for r in all_routes):
                        all_routes.append(route_data)
                        print(f"✅ Added route to list (total: {len(all_routes)})")
                    else:
                        print(f"⏩ Duplicate route, skipped")
        
        except Exception as e:
            print(f"❌ Error processing offset {offset}: {e}")
            continue
    
    print(f"\n✅ Total unique routes found: {len(all_routes)}")
    return all_routes

def get_all_transit_alternatives(origin, destination, departure_time=None, time_window_minutes=60):
    """Wrapper for async function to maintain compatibility"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        return loop.run_until_complete(get_all_transit_alternatives_async(origin, destination, departure_time, time_window_minutes))
    finally:
        loop.close()

async def find_best_transit_route_with_oasa_async(start_location: Location, destinations: List[Location], departure_time=None, return_alternatives=False):
    """Βρίσκει τη ΒΕΛΤΙΣΤΗ διαδρομή με ΟΑΣΑ real-time (async version)
    
    Args:
        start_location: Starting location
        destinations: List of destination locations
        departure_time: Optional departure time
        return_alternatives: If True, returns top 5 routes instead of just best one
    """
    
    print(f"\n{'#'*60}")
    print(f"🚀 DEBUG: Starting route optimization")
    print(f"🚀 DEBUG: Start: {start_location.name}")
    print(f"🚀 DEBUG: Destinations: {[d.name for d in destinations]}")
    print(f"🚀 DEBUG: Return alternatives: {return_alternatives}")
    print(f"{'#'*60}\n")
    
    start_coords = geocode_location(start_location)
    print(f"📍 DEBUG: Start coordinates: {start_coords}")
    
    if len(destinations) == 1:
        dest_coords = geocode_location(destinations[0])
        print(f"📍 DEBUG: Destination coordinates: {dest_coords}")
        
        all_routes = await get_all_transit_alternatives_async(
            f"{start_coords[0]},{start_coords[1]}",
            f"{dest_coords[0]},{dest_coords[1]}",
            departure_time,
            time_window_minutes=90
        )
        
        if not all_routes:
            print("❌ DEBUG: No routes found")
            return None
        
        print(f"✅ DEBUG: Found {len(all_routes)} routes")
        
        # Sort routes by duration
        sorted_routes = sorted(all_routes, key=lambda r: r.get('duration', float('inf')))
        
        # If alternatives requested, return top 5
        if return_alternatives:
            routes_to_return = sorted_routes[:5]  # Return up to 5 alternatives
            formatted_routes = []
            
            for route in routes_to_return:
                formatted_route = format_route_response(route, start_location, destinations[0], departure_time, len(all_routes))
                if formatted_route:
                    formatted_routes.append(formatted_route)
            
            print(f"✅ DEBUG: Returning {len(formatted_routes)} alternative routes")
            return {"alternatives": formatted_routes}
        
        # Otherwise return just the best route
        best_route = sorted_routes[0]
        return format_route_response(best_route, start_location, destinations[0], departure_time, len(all_routes))
    
    return None


def format_route_response(route, start_location, destination, departure_time, total_alternatives):
    """Helper function to format a single route into response format"""
    # Convert units and format properly
    total_duration_seconds = route.get('duration', 0)
    total_duration_minutes = int(round(total_duration_seconds / 60))  # Integer minutes, rounded
    total_distance_meters = route.get('distance', 0)
    total_distance_km = round(total_distance_meters / 1000, 2)
    
    # Format timestamps as ISO strings
    athens_tz = pytz.timezone('Europe/Athens')
    dep_ts = route.get('departure_timestamp')
    arr_ts = route.get('arrival_timestamp')
    
    # Handle timestamps properly
    if isinstance(dep_ts, (int, float)) and dep_ts > 0:
        dep_datetime = datetime.fromtimestamp(dep_ts, tz=pytz.UTC).astimezone(athens_tz)
        departure_time_str = dep_datetime.isoformat()
    else:
        if not departure_time:
            departure_time = datetime.now(athens_tz)
        departure_time_str = departure_time.isoformat()
    
    if isinstance(arr_ts, (int, float)) and arr_ts > 0:
        arr_datetime = datetime.fromtimestamp(arr_ts, tz=pytz.UTC).astimezone(athens_tz)
        arrival_time_str = arr_datetime.isoformat()
    else:
        # Calculate arrival based on departure + duration
        if isinstance(dep_ts, (int, float)) and dep_ts > 0:
            arr_datetime = datetime.fromtimestamp(dep_ts, tz=pytz.UTC).astimezone(athens_tz) + timedelta(seconds=total_duration_seconds)
        else:
            if not departure_time:
                departure_time = datetime.now(athens_tz)
            arr_datetime = departure_time + timedelta(seconds=total_duration_seconds)
        arrival_time_str = arr_datetime.isoformat()
    
    return {
        "optimized_order": [start_location.name, destination.name],
        "total_duration": total_duration_minutes,
        "total_distance": total_distance_km,
        "departure_time": departure_time_str,
        "arrival_time": arrival_time_str,
        "overall_eta": arrival_time_str,
        "steps": route.get('steps', []),
        "summary": f"Route from {start_location.name} to {destination.name}",
        "alternative_routes_checked": total_alternatives,
        "route_description": get_route_description(route.get('steps', [])),
        "uses_real_time_oasa": route.get('uses_real_time_oasa', False)
    }




def find_best_transit_route_with_oasa(start_location: Location, destinations: List[Location], departure_time=None):
    """Βρίσκει τη ΒΕΛΤΙΣΤΗ διαδρομή με ΟΑΣΑ real-time"""
    
    print(f"\n{'#'*60}")
    print(f"🚀 DEBUG: Starting route optimization")
    print(f"🚀 DEBUG: Start: {start_location.name}")
    print(f"🚀 DEBUG: Destinations: {[d.name for d in destinations]}")
    print(f"{'#'*60}\n")
    
    start_coords = geocode_location(start_location)
    print(f"📍 DEBUG: Start coordinates: {start_coords}")
    
    if len(destinations) == 1:
        dest_coords = geocode_location(destinations[0])
        print(f"📍 DEBUG: Destination coordinates: {dest_coords}")
        
        all_routes = get_all_transit_alternatives(
            f"{start_coords[0]},{start_coords[1]}",
            f"{dest_coords[0]},{dest_coords[1]}",
            departure_time,
            time_window_minutes=90
        )
        
        if not all_routes:
            print(f"❌ DEBUG: No routes found from Google Maps")
            return None
        
        print(f"\n🔍 Found {len(all_routes)} alternative routes from Google Maps")
        
        athens_tz = pytz.timezone('Europe/Athens')
        oasa_reference_time = datetime.now(athens_tz)
        
        print(f"🕐 DEBUG: OASA reference time (NOW in Athens): {oasa_reference_time}")
        print(f"🕐 DEBUG: User departure time: {departure_time}")
        
        enriched_routes = []
        for idx, route in enumerate(all_routes):
            print(f"\n--- Enriching route {idx+1}/{len(all_routes)} ---")
            enriched_steps = []
            
            for step in route['steps']:
                enriched_step = enrich_step_with_oasa(step, oasa_reference_time)
                enriched_steps.append(enriched_step)
            
            route['steps'] = enriched_steps
            enriched_routes.append(route)
        
        print(f"\n{'='*60}")
        print(f"🎯 DEBUG: Scoring routes")
        print(f"{'='*60}")
        
        best_route = None
        # Αλλάζουμε το όνομα σε "best_total_score" για να είναι πιο σαφές
        best_total_score = float('inf') 
        
        # Παίρνουμε το timestamp του "ΤΩΡΑ" για να υπολογίσουμε την αναμονή
        now_timestamp = oasa_reference_time.timestamp()

        for idx, route in enumerate(enriched_routes):
            # 1. Παίρνουμε το σκορ "προφίλ" (μετρό, μεταφορές, κλπ)
            profile_score = score_route(route) 
            
            # 2. Παίρνουμε το timestamp αναχώρησης της διαδρομής
            dep_timestamp = route['departure_timestamp']
            
            # 3. Υπολογίζουμε τον χρόνο αναμονής σε δευτερόλεπτα
            wait_time = max(0, dep_timestamp - now_timestamp)
            
            # 4. (Προαιρετικό) Αν μια διαδρομή έχει ΟΑΣΑ, της δίνουμε bonus
            #    γιατί είμαστε σίγουροι γι' αυτήν.
            oasa_bonus = 0
            has_oasa = any(s.get('oasa_real_time') for s in route['steps'])
            if has_oasa:
                oasa_bonus = -300 # Bonus 5 λεπτών
            
            # 5. Ο ΝΕΟΣ ΣΥΝΟΛΙΚΟΣ ΣΚΟΡ είναι:
            # (Χρόνος Αναμονής) + (Διάρκεια Ταξιδιού + Ποινές) + (Bonus)
            # Σημείωση: το profile_score ήδη περιέχει το 'duration'
            total_score = wait_time + profile_score + oasa_bonus
            
            desc = get_route_description(route['steps'])
            oasa_marker = "✅ ΟΑΣΑ" if has_oasa else "❌"
            
            print(f"{oasa_marker} Route {idx+1}: {desc}")
            print(f"   Wait: {wait_time//60:.0f}min | Duration: {route['duration']//60}min | Profile Score: {profile_score:.0f} | TOTAL: {total_score:.0f}")

            if total_score < best_total_score:
                best_total_score = total_score
                best_route = route
                print(f"   ⭐ NEW BEST ROUTE!")
        if not best_route:
            print(f"❌ DEBUG: No best route selected")
            return None
        
        print(f"\n{'='*60}")
        print(f"✅ DEBUG: Best route selected with score: {best_total_score:.0f}")
        print(f"{'='*60}\n")
        
        first_transit = next((s for s in best_route['steps'] if s['travel_mode'] == 'TRANSIT'), None)
        
        if first_transit and first_transit.get('oasa_real_time'):
            oasa_dep_time_str = first_transit['oasa_real_time']['actual_departure_time']
            print(f"🕐 DEBUG: Using OASA departure time: {oasa_dep_time_str}")
            
            try:
                dep_time = datetime.strptime(f"{oasa_reference_time.date()} {oasa_dep_time_str}", "%Y-%m-%d %H:%M")
                dep_time = athens_tz.localize(dep_time)
                
                walking_before = sum(s['duration'] for s in best_route['steps'] 
                                   if s['step_number'] < first_transit['step_number'] and s['travel_mode'] == 'WALKING')
                dep_time = dep_time - timedelta(seconds=walking_before)
                print(f"🕐 DEBUG: Adjusted departure time (with walking): {dep_time}")
            except Exception as e:
                print(f"⚠️ DEBUG: Error parsing OASA time: {e}")
                dep_time = oasa_reference_time
        else:
            dep_time = departure_time if departure_time else oasa_reference_time
            if not hasattr(dep_time, 'tzinfo') or dep_time.tzinfo is None:
                dep_time = athens_tz.localize(dep_time)
        
        arr_time = dep_time + timedelta(seconds=best_route['duration'])
        print(f"🕐 DEBUG: Final departure: {dep_time}, arrival: {arr_time}")
        
        route_desc = get_route_description(best_route['steps'])
        uses_oasa = any(s.get('oasa_real_time') for s in best_route['steps'])
        
        result = {
            'optimized_order': [destinations[0].name],
            'total_duration': best_route['duration'] // 60,
            'total_distance': best_route['distance'] / 1000,
            'departure_time': dep_time.isoformat(),
            'arrival_time': arr_time.isoformat(),
            'overall_eta': arr_time.strftime('%H:%M'),
            'steps': best_route['steps'],
            'summary': f"Από {start_location.name} στο {destinations[0].name}",
            'alternative_routes_checked': len(all_routes),
            'route_description': route_desc,
            'uses_real_time_oasa': uses_oasa
        }
        
        print(f"\n{'#'*60}")
        print(f"✅ DEBUG: Route optimization complete!")
        print(f"{'#'*60}\n")
        
        return result
    
    return None

# ==================== API ENDPOINTS ====================

@app.get("/")
async def root():
    return {
        "message": "Unified Backend API - Routes & AI",
        "version": "2.0.0",
        "status": "running",
        "services": {
            "route_optimization": "✅ Available",
            "oasa_integration": "✅ Available",
            "ai_agent": "✅ Available" if ai_agent else "❌ Unavailable"
        },
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint for all services."""
    global aiohttp_session
    
    return {
        "status": "healthy",
        "version": "7.0",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "google_maps": "✅ OK" if GOOGLE_MAPS_API_KEY else "❌ No API Key",
            "oasa": f"✅ {len(OASA_ROUTES_CACHE['data'])} routes cached",
            "ai_agent": "✅ operational" if ai_agent else "❌ unavailable"
        },
        "optimizations": [
            "Async OASA API calls",
            "Connection pooling (50 connections)",
            "Parallel Google Maps fetching",
            "Batch OASA enrichment"
        ],
        "cache_status": {
            "routes_cached": len(OASA_ROUTES_CACHE['data']),
            "last_refresh": datetime.fromtimestamp(OASA_ROUTES_CACHE['last_fetched']).isoformat() if OASA_ROUTES_CACHE['last_fetched'] > 0 else "never"
        },
        "session_active": aiohttp_session is not None and not aiohttp_session.closed
    }

@app.get("/api/stats")
async def get_stats():
    """Statistics endpoint"""
    return {
        "cache": {
            "total_routes": len(OASA_ROUTES_CACHE['data']),
            "lines_mapped": len(OASA_ROUTES_CACHE['lookup_line_to_route']),
            "route_codes_mapped": len(OASA_ROUTES_CACHE['lookup_route_to_line']),
            "line_codes_mapped": len(OASA_ROUTES_CACHE['lookup_line_to_linecode']),
            "cache_age_hours": (time.time() - OASA_ROUTES_CACHE['last_fetched']) / 3600 if OASA_ROUTES_CACHE['last_fetched'] > 0 else 0
        },
        "performance": {
            "connection_pool_size": 50,
            "max_workers": 10,
            "time_window_minutes": 90
        }
    }

@app.get("/api/autocomplete")
async def autocomplete_places(input: str):
    """Google Places Autocomplete API for destination suggestions"""
    if not input or len(input) < 2:
        return {"predictions": []}
    
    try:
        # Use Google Places Autocomplete API
        result = gmaps.places_autocomplete(
            input_text=input,
            location=(37.9838, 23.7275),  # Athens center
            radius=50000,  # 50km radius
            language='el',  # Greek language
            components={'country': 'gr'}  # Greece only
        )
        
        return {"predictions": result}
    except Exception as e:
        print(f"❌ Autocomplete error: {e}")
        return {"predictions": [], "error": str(e)}

@app.post("/api/optimize-route")
async def optimize_route(request: RouteRequest, alternatives: bool = False):
    """Βρίσκει τη ΒΕΛΤΙΣΤΗ διαδρομή (ή πολλαπλές εναλλακτικές αν alternatives=True)"""
    
    departure_time = None
    athens_tz = pytz.timezone('Europe/Athens')

    if request.departure_time:
        departure_time = datetime.fromisoformat(request.departure_time)
    else:
        departure_time = datetime.now(athens_tz)
    
    if not hasattr(departure_time, 'tzinfo') or departure_time.tzinfo is None:
        departure_time = athens_tz.localize(departure_time)

    try:
        result = await find_best_transit_route_with_oasa_async(
            request.start_location,
            request.destinations,
            departure_time,
            return_alternatives=alternatives
        )
        
        if not result:
            return {"error": "Could not calculate route"}
        
        # If alternatives are returned, result will have "alternatives" key
        if alternatives and "alternatives" in result:
            print(f"🔍 DEBUG: Returning {len(result['alternatives'])} route alternatives")
        else:
            print(f"🔍 DEBUG: Result keys: {list(result.keys())}")
            print(f"🔍 DEBUG: total_duration type: {type(result.get('total_duration'))}, value: {result.get('total_duration')}")
        
        return result
    except Exception as e:
        print(f"❌ ERROR in optimize_route: {e}")
        traceback.print_exc()
        return {"error": f"Route optimization failed: {str(e)}"}

@app.get("/api/test-oasa")
async def test_oasa():
    """Test ΟΑΣΑ API"""
    print("\n🧪 Testing OASA API...")
    
    routes = oasa_get_routes() 
    print(f"Routes: {len(routes)} (from cache)")
    
    if routes:
        sample_route = routes[0]
        route_code = sample_route.get('RouteCode')
        stops = oasa_get_stops_for_route(route_code)
        print(f"Stops for route {route_code}: {len(stops)}")
        
        if stops:
            sample_stop = stops[0]
            stop_code = sample_stop.get('StopCode')
            arrivals = oasa_get_stop_arrivals(stop_code)
            print(f"Arrivals for stop {stop_code}: {len(arrivals)}")
            
            return {
                "status": "✅ OASA API Working",
                "routes_count": len(routes),
                "sample_route": sample_route,
                "stops_count": len(stops),
                "sample_stop": sample_stop,
                "arrivals_count": len(arrivals),
                "sample_arrivals": arrivals[:3]
            }
    
    return {"status": "❌ OASA API Error"}

@app.get("/api/get-schedule/{line_name}")
async def get_schedule(line_name: str):
    """Test: Παίρνει το σταθερό πρόγραμμα για μια γραμμή"""
    schedule = oasa_get_static_schedule(line_name)
    if schedule:
        return {"line": line_name, "schedule": schedule}
    else:
        return {"error": "Could not find schedule", "line": line_name}

# ==================== AI AGENT ENDPOINTS ====================

@app.post("/api/ai/query", response_model=AIQueryResponse)
async def ai_query(request: AIQueryRequest):
    """
    Process a user query with the AI agent and return comprehensive information.
    
    The agent will:
    - Search for weather information if relevant
    - Find events at the location
    - Check traffic conditions, road closures, and λαϊκές
    - Resolve location names
    - Use fallback deep searches when needed
    """
    if not ai_agent:
        raise HTTPException(
            status_code=503,
            detail="AI Agent is not available. Check if GEMINI_API_KEY is set."
        )
    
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
        result = ai_agent.process_query(request.query, context if context else None)
        
        return AIQueryResponse(**result)
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing AI query: {str(e)}"
        )

@app.post("/api/ai/weather")
async def ai_weather(
    location: str = Body(..., embed=True),
    date: Optional[str] = Body(None, embed=True)
):
    """Specialized endpoint for weather queries."""
    if not ai_agent:
        raise HTTPException(status_code=503, detail="AI Agent not available")
    
    query = f"What is the weather in {location}"
    if date:
        query += f" on {date}"
    query += "?"
    
    return await ai_query(AIQueryRequest(
        query=query,
        location=location,
        date=date
    ))

@app.post("/api/ai/traffic")
async def ai_traffic(
    location: str = Body(..., embed=True),
    date: Optional[str] = Body(None, embed=True)
):
    """Specialized endpoint for traffic queries."""
    if not ai_agent:
        raise HTTPException(status_code=503, detail="AI Agent not available")
    
    query = f"What is the traffic situation in {location}"
    if date:
        query += f" on {date}"
    query += "? Include any road closures, construction, and λαϊκές."
    
    return await ai_query(AIQueryRequest(
        query=query,
        location=location,
        date=date
    ))

@app.post("/api/ai/events")
async def ai_events(
    location: str = Body(..., embed=True),
    date: Optional[str] = Body(None, embed=True)
):
    """Specialized endpoint for events queries."""
    if not ai_agent:
        raise HTTPException(status_code=503, detail="AI Agent not available")
    
    query = f"What events are happening in {location}"
    if date:
        query += f" on {date}"
    query += "?"
    
    return await ai_query(AIQueryRequest(
        query=query,
        location=location,
        date=date
    ))

@app.post("/api/ai/resolve-location")
async def ai_resolve_location(
    location_query: str = Body(..., embed=True)
):
    """Resolve a location name or query."""
    if not ai_agent:
        raise HTTPException(status_code=503, detail="AI Agent not available")
    
    query = f"What is the exact location for '{location_query}'? Help me understand different ways this location might be named."
    
    return await ai_query(AIQueryRequest(
        query=query,
        location=location_query
    ))

# ==================== END AI AGENT ENDPOINTS ====================

if __name__ == "__main__":
    import uvicorn
    if not GOOGLE_MAPS_API_KEY:
        print("\n" + "="*50)
        print("⚠️  WARNING: GOOGLE_MAPS_API_KEY is not set.")
        print("Set it in your environment before running:")
        print('export GOOGLE_MAPS_API_KEY="YOUR_KEY_HERE"')
        print("="*50 + "\n")
    
    print("\n🚀 Starting Backend Server...")
    print(f"📡 Backend URL: http://0.0.0.0:8000")
    print(f"📖 API Docs: http://0.0.0.0:8000/docs")
    print(f"✅ AI Agent: {'Enabled' if ai_agent else 'Disabled'}")
    print(f"✅ OASA Integration: Enabled")
    print(f"✅ Google Maps API: {'Enabled' if GOOGLE_MAPS_API_KEY else 'Disabled'}")
    print("\n")
    
    # Use the string format for reload to work properly
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)