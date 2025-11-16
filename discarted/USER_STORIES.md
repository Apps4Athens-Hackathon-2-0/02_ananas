# SnapMatics - User Stories

## Phase 1: MVP (Minimum Viable Product)

### Epic 1: Core Mapping System

#### US-1.1: View Map with Current Location
**As a** user  
**I want to** see an interactive map with my current location  
**So that** I can understand where I am in relation to bus stops and routes  

**Acceptance Criteria:**
- App requests location permission on first launch
- Map loads with user's current position centered
- Blue dot indicates user location with accuracy circle
- Default Athens view loads if location permission denied
- Map displays using Leaflet.js with OpenStreetMap tiles

#### US-1.2: Toggle Map Provider
**As a** user  
**I want to** switch between OpenStreetMap and Google Maps  
**So that** I can use my preferred map style  

**Acceptance Criteria:**
- Settings menu includes map provider toggle
- Switching providers preserves current map position and zoom level
- User preference persists across sessions
- Smooth transition between map providers

#### US-1.3: View Bus Stops on Map
**As a** user  
**I want to** see all nearby bus stops marked on the map  
**So that** I can find the closest stop to my location  

**Acceptance Criteria:**
- Bus stops appear as custom markers on map
- Markers display within current viewport
- Tapping marker shows stop name and served routes
- Markers cluster when zoomed out to avoid clutter

#### US-1.4: View Bus Routes on Map
**As a** user  
**I want to** see bus route paths drawn on the map  
**So that** I can visualize where buses travel  

**Acceptance Criteria:**
- Routes display as colored polylines
- Each route has a distinct color
- Route lines show stop sequences with directional arrows
- Selecting a route highlights it and dims others

#### US-1.5: Access Map Offline
**As a** user  
**I want to** use cached map tiles when offline  
**So that** I can view maps without internet connection  

**Acceptance Criteria:**
- Service worker caches visited map tiles
- Offline indicator displays when no connection
- Previously viewed areas remain accessible offline
- App gracefully handles missing tiles

---

### Epic 2: OASA Data Integration

#### US-2.1: View Bus Schedules
**As a** user  
**I want to** see bus schedules for any stop  
**So that** I know when buses arrive  

**Acceptance Criteria:**
- Stop detail view shows all routes serving that stop
- Schedule displays next 3-5 arrivals with times
- Schedules show both scheduled and real-time data
- Refresh button updates schedule data

#### US-2.2: Track Buses in Real-Time
**As a** user  
**I want to** see live bus positions on the map  
**So that** I know exactly where my bus is  

**Acceptance Criteria:**
- Active buses display as moving icons on routes
- Bus icons show route number and direction
- Positions update every 30-60 seconds
- Selected bus highlights with ETA to next stops

#### US-2.3: Receive Service Disruption Alerts
**As a** user  
**I want to** be notified of service disruptions  
**So that** I can plan alternative routes  

**Acceptance Criteria:**
- Alert banner displays active service alerts
- Affected routes highlighted on map
- Notifications include disruption type and duration
- Users can dismiss or snooze alerts

#### US-2.4: View Stop Information
**As a** user  
**I want to** access detailed stop information  
**So that** I know stop facilities and accessibility  

**Acceptance Criteria:**
- Stop details include address, stop code, and coordinates
- Accessibility information displayed (wheelchair access, shelter)
- List of all routes serving the stop
- Distance from user's current location

---

### Epic 3: Route Planning & Optimization

#### US-3.1: Search for Destinations
**As a** user  
**I want to** search for a destination by name or address  
**So that** I can plan a route there  

**Acceptance Criteria:**
- Search bar with autocomplete suggestions
- Results include POIs, addresses, and landmarks
- Recent searches display for quick access
- Can search by clicking map location

#### US-3.2: Get Optimal Route Suggestions
**As a** user  
**I want to** see multiple route options to my destination  
**So that** I can choose the best one for my needs  

**Acceptance Criteria:**
- At least 3 route alternatives displayed
- Each route shows: total time, walking distance, transfers, cost
- Routes sorted by default optimization (fastest)
- Visual preview of route on map

#### US-3.3: Compare Route Options
**As a** user  
**I want to** compare routes side-by-side  
**So that** I can make an informed decision  

**Acceptance Criteria:**
- Route comparison view shows key metrics
- Can toggle between: fastest, least transfers, least walking
- Walking segments clearly indicated
- Transfer points highlighted with wait times

#### US-3.4: Receive Dynamic Rerouting
**As a** user  
**I want to** get alternative routes when disruptions occur  
**So that** I don't get stuck waiting for delayed buses  

**Acceptance Criteria:**
- App detects significant delays or cancellations
- Alternative routes suggested automatically
- User can accept or dismiss rerouting
- Rerouting considers current user location

#### US-3.5: View Step-by-Step Navigation
**As a** user  
**I want to** see detailed turn-by-turn instructions  
**So that** I can follow my route easily  

**Acceptance Criteria:**
- Step-by-step list with icons for walk/bus/transfer
- Current step highlighted during navigation
- Time remaining and distance to next action
- Voice guidance for walking segments (future enhancement)

---

### Epic 4: Data Caching & Offline Mode

#### US-4.1: Cache Bus Stop Data
**As a** user  
**I want to** access bus stop information offline  
**So that** I can plan routes without internet  

**Acceptance Criteria:**
- Stop locations and metadata cached in IndexedDB
- Cache updates when online and data changes
- Offline indicator shows data freshness
- Cache size manageable (configurable limit)

#### US-4.2: Save Favorite Routes
**As a** user  
**I want to** save frequently used routes  
**So that** I can access them quickly  

**Acceptance Criteria:**
- Heart icon to favorite a route
- Favorites accessible from main menu
- Custom names for favorite routes
- Favorites synced across devices (optional backend)

#### US-4.3: View Recent Searches
**As a** user  
**I want to** see my recent destination searches  
**So that** I can quickly repeat common trips  

**Acceptance Criteria:**
- Recent searches list (max 10 items)
- One-tap to restart route search
- Clear individual or all recent searches
- Searches persist across app sessions

#### US-4.4: Store User Preferences
**As a** user  
**I want to** my settings saved automatically  
**So that** I don't have to reconfigure the app  

**Acceptance Criteria:**
- Preferences stored in IndexedDB
- Includes: map provider, optimization preference, units, language
- Settings preserved after app close/reopen
- Export/import settings (advanced)

---

## Phase 2: AI Integration

### Epic 5: AI Chatbot Trip Planning

#### US-5.1: Ask for Routes in Natural Language
**As a** user  
**I want to** ask "Take me to Acropolis Museum"  
**So that** I can plan trips conversationally  

**Acceptance Criteria:**
- Chat interface accessible from main screen
- Understands destination names and landmarks
- Extracts intent and generates route options
- Handles follow-up questions in context

#### US-5.2: Get Context-Aware Suggestions
**As a** user  
**I want to** receive route suggestions based on time and preferences  
**So that** I get personalized recommendations  

**Acceptance Criteria:**
- AI considers current time and day of week
- Suggests optimal departure times
- Accounts for user's saved preferences (e.g., avoid transfers)
- Warns about peak hours and crowds

#### US-5.3: Plan Multi-Destination Trips
**As a** user  
**I want to** say "Visit museum, then lunch, then shopping"  
**So that** I can plan complex itineraries efficiently  

**Acceptance Criteria:**
- Chatbot extracts multiple destinations
- Optimizes stop order for minimal travel time
- Provides combined route with all legs
- Estimates total time and cost

#### US-5.4: Set Trip Constraints
**As a** user  
**I want to** specify "Arrive by 2 PM" or "Under €5"  
**So that** routes meet my requirements  

**Acceptance Criteria:**
- Chatbot understands time and budget constraints
- Filters routes that don't meet criteria
- Suggests alternatives if no routes match
- Explains why certain routes excluded

---

### Epic 6: Local Knowledge & Recommendations

#### US-6.1: Get POI Recommendations
**As a** user  
**I want to** ask "Good restaurants near Syntagma"  
**So that** I get recommendations with routing  

**Acceptance Criteria:**
- Chatbot queries Google Places API
- Returns 5-10 relevant suggestions with ratings
- Each suggestion includes route from current location
- Can filter by cuisine, price, hours

#### US-6.2: Access Cultural Site Information
**As a** user  
**I want to** ask about museum hours and tickets  
**So that** I can plan visits effectively  

**Acceptance Criteria:**
- Knowledge base includes major Athens attractions
- Provides hours, prices, accessibility info
- Suggests best times to visit (crowd levels)
- Offers routing with arrival time estimates

#### US-6.3: Find Accessible Routes
**As a** user with mobility needs  
**I want to** request wheelchair-accessible routes  
**So that** I can travel comfortably  

**Acceptance Criteria:**
- Chatbot filters for accessible stops only
- Indicates which buses have low-floor access
- Highlights elevators and ramps
- Shows accessible walking paths

#### US-6.4: Get Event-Based Routing
**As a** user  
**I want to** avoid areas with protests or events  
**So that** I don't get stuck in delays  

**Acceptance Criteria:**
- System monitors real-time event data
- Chatbot warns about affected areas
- Suggests alternative routes automatically
- Shows event locations on map

---

### Epic 7: AI Data Enhancement

#### US-7.1: View Traffic Announcements
**As a** user  
**I want to** see official traffic updates  
**So that** I know about road closures and detours  

**Acceptance Criteria:**
- Web scraper fetches Athens traffic announcements
- Updates displayed in notifications panel
- Affected routes highlighted on map
- Links to official sources for details

#### US-7.2: Get Bus Delay Predictions
**As a** user  
**I want to** know if my bus is likely to be delayed  
**So that** I can adjust my plans  

**Acceptance Criteria:**
- ML model predicts delays based on historical data
- Predictions show probability and estimated delay
- Considers time of day, weather, traffic
- Updates as real-time data becomes available

#### US-7.3: See Crowd Level Estimates
**As a** user  
**I want to** know how crowded stops and buses are  
**So that** I can avoid uncomfortable situations  

**Acceptance Criteria:**
- Crowd levels shown as low/medium/high
- Based on historical ridership patterns
- Real-time occupancy when available from OASA
- Suggests less crowded alternative routes

#### US-7.4: Get Optimal Departure Time
**As a** user planning a future trip  
**I want to** know the best time to leave  
**So that** I minimize total travel time  

**Acceptance Criteria:**
- AI analyzes historical patterns for route
- Suggests 3 departure time windows
- Shows trade-offs (speed vs. comfort vs. cost)
- Accounts for user's walking speed preference

---

### Epic 8: Public Transport Information Service

#### US-8.1: Ask Transport System FAQs
**As a** user (especially visitor)  
**I want to** ask "How do I buy a ticket?"  
**So that** I understand the system  

**Acceptance Criteria:**
- RAG knowledge base with transport FAQs
- Chatbot provides clear, concise answers
- Includes visual guides where helpful
- Available in multiple languages

#### US-8.2: Get Ticket Pricing Information
**As a** user  
**I want to** know ticket costs for my route  
**So that** I can budget my trip  

**Acceptance Criteria:**
- Chatbot calculates ticket cost for route
- Explains single vs. daily vs. monthly passes
- Suggests most economical option
- Links to purchase locations or apps

#### US-8.3: Receive Maintenance Updates
**As a** user  
**I want to** know about planned service changes  
**So that** I can plan around them  

**Acceptance Criteria:**
- Scheduled maintenance displayed in alerts
- Future-dated alerts shown in advance
- Option to subscribe to specific route alerts
- Calendar view of upcoming service changes

#### US-8.4: Get First-Time User Assistance
**As a** new user  
**I want to** guided help on using the app  
**So that** I can learn features quickly  

**Acceptance Criteria:**
- Interactive tutorial on first launch
- Chatbot offers tips proactively
- Help button accessible from every screen
- Video tutorials for complex features (optional)

---

## Phase 3: User Interface & Experience

### Epic 9: Mobile-Optimized Interface

#### US-9.1: Use Touch-Friendly Controls
**As a** mobile user  
**I want to** easily tap buttons and controls  
**So that** I can use the app without frustration  

**Acceptance Criteria:**
- All tap targets minimum 44px × 44px
- Comfortable spacing between interactive elements
- Visual feedback on touch (ripple effect)
- No accidental taps from proximity

#### US-9.2: Navigate with Bottom Sheet
**As a** mobile user  
**I want to** access features via swipeable bottom panel  
**So that** the map stays visible while I interact  

**Acceptance Criteria:**
- Bottom sheet for route details and search
- Drag handle for expand/collapse
- Snap points: minimized, half, full screen
- Smooth animation and gesture response

#### US-9.3: Use Swipe Gestures
**As a** mobile user  
**I want to** swipe to navigate between screens  
**So that** navigation feels natural  

**Acceptance Criteria:**
- Swipe left/right for route alternatives
- Swipe down to dismiss modals
- Swipe up to expand route details
- Visual indicators for swipeable areas

#### US-9.4: Install as Progressive Web App
**As a** mobile user  
**I want to** add the app to my home screen  
**So that** it feels like a native app  

**Acceptance Criteria:**
- PWA manifest configured
- Install prompt appears after 2-3 uses
- App icon matches branding
- Launches in standalone mode (no browser UI)

---

### Epic 10: Desktop & Responsive Design

#### US-10.1: Use Sidebar Navigation
**As a** desktop user  
**I want to** access features in a persistent sidebar  
**So that** I can multitask efficiently  

**Acceptance Criteria:**
- Left sidebar for search, routes, favorites
- Collapsible sidebar to maximize map space
- Keyboard shortcut to toggle sidebar (Ctrl+B)
- Resizable sidebar width

#### US-10.2: Compare Routes in Multi-Panel View
**As a** desktop user  
**I want to** see multiple routes simultaneously  
**So that** I can compare them easily  

**Acceptance Criteria:**
- Split-screen view for 2-3 routes
- Each panel shows full route details
- Synchronized map highlighting
- Print layout for route comparisons

#### US-10.3: Use Keyboard Shortcuts
**As a** power user  
**I want to** control the app with keyboard  
**So that** I can work faster  

**Acceptance Criteria:**
- Searchable shortcut reference (Ctrl+/)
- Common actions: Search (Ctrl+K), Favorites (Ctrl+F), Settings (Ctrl+,)
- Tab navigation through interactive elements
- Escape to close modals/menus

#### US-10.4: Print Route Summaries
**As a** desktop user  
**I want to** print my route details  
**So that** I have a physical reference  

**Acceptance Criteria:**
- Print-friendly CSS stylesheet
- Includes map snapshot, turn-by-turn steps, times
- QR code linking back to live route (optional)
- Compact single-page layout

---

### Epic 11: Visual Design & Theming

#### US-11.1: Use Modern Glassmorphism UI
**As a** user  
**I want to** enjoy a visually appealing interface  
**So that** using the app is pleasant  

**Acceptance Criteria:**
- Menus and cards use backdrop-filter blur
- Semi-transparent panels over map
- Smooth shadows and rounded corners
- Athens-inspired color palette (blue/white)

#### US-11.2: Switch to Dark Mode
**As a** user (especially at night)  
**I want to** enable dark mode  
**So that** the app is easier on my eyes  

**Acceptance Criteria:**
- Dark mode toggle in settings
- Automatic based on system preference
- Dark map style when dark mode active
- All UI elements adapt to dark theme

#### US-11.3: Use High Contrast Mode
**As a** user with visual impairment  
**I want to** enable high contrast colors  
**So that** I can read content clearly  

**Acceptance Criteria:**
- High contrast toggle in accessibility settings
- WCAG AA compliance for color contrast
- Bold text and thicker lines
- Works with screen readers

#### US-11.4: View Color-Blind Friendly Routes
**As a** color-blind user  
**I want to** distinguish routes without relying on color  
**So that** I can use the app effectively  

**Acceptance Criteria:**
- Routes use patterns in addition to colors
- Icons and labels for route identification
- Color palette tested for deuteranopia/protanopia
- User can select color-blind mode in settings

---

### Epic 12: Interactive Map Features

#### US-12.1: View Animated Route Drawing
**As a** user  
**I want to** see my route animate on the map  
**So that** I can visualize the journey  

**Acceptance Criteria:**
- Route polyline animates from start to destination
- Walking segments in one color, bus in another
- Animation speed adjustable (fast/medium/slow)
- Can skip animation for instant display

#### US-12.2: Track Real-Time Bus Position
**As a** user during navigation  
**I want to** see my bus move on the map  
**So that** I know it's approaching  

**Acceptance Criteria:**
- Bus icon updates position every 30 seconds
- Smooth interpolation between position updates
- ETA dynamically recalculates
- Notification when bus is 5 minutes away

#### US-12.3: See Live ETA Countdown
**As a** user waiting at a stop  
**I want to** see countdown timer for my bus  
**So that** I know exactly when to board  

**Acceptance Criteria:**
- Countdown in minutes and seconds
- Updates in real-time
- Visual progress bar
- Alert when bus arrives (vibration + sound)

#### US-12.4: View Bus Occupancy Indicators
**As a** user  
**I want to** know how full the bus is  
**So that** I can decide to wait for next one  

**Acceptance Criteria:**
- Occupancy shown as: empty/seats available/standing room/full
- Icon-based visual indicator
- Historical data when real-time unavailable
- Updates as bus approaches stop

---

### Epic 13: Smart Route Management

#### US-13.1: Start New Search Quickly
**As a** user  
**I want to** tap floating button to search  
**So that** I can start new trip anytime  

**Acceptance Criteria:**
- FAB (Floating Action Button) always visible on map
- Opens search interface on tap
- Position doesn't block critical map areas
- Animates smoothly when opening/closing

#### US-13.2: Refresh Route Manually
**As a** user  
**I want to** pull to refresh route data  
**So that** I get latest information  

**Acceptance Criteria:**
- Pull-to-refresh gesture on mobile
- Manual refresh button on desktop
- Loading spinner during refresh
- Timestamp shows last update time

#### US-13.3: Auto-Refresh During Navigation
**As a** user actively navigating  
**I want to** automatic updates every 5 minutes  
**So that** I always have current information  

**Acceptance Criteria:**
- Auto-refresh when app in foreground
- Refresh on app resume from background
- Pause auto-refresh when battery low
- User notification on significant changes

#### US-13.4: Share Route with Others
**As a** user  
**I want to** share my route via messaging/email  
**So that** friends can meet me or follow along  

**Acceptance Criteria:**
- Share button generates deep link
- Link opens app with route preloaded
- Fallback to web view for non-app users
- Option to share as text summary or live tracking link

---

### Epic 14: Destination & Location Management

#### US-14.1: Browse Destination Suggestions
**As a** user  
**I want to** scroll through popular destinations  
**So that** I discover places to visit  

**Acceptance Criteria:**
- Horizontal scrollable carousel of suggestions
- Categories: museums, restaurants, nightlife, parks
- Each card shows image, name, distance, rating
- Tap to see route options

#### US-14.2: Access Recent Searches Quickly
**As a** user  
**I want to** see my recent searches on search screen  
**So that** I can repeat trips easily  

**Acceptance Criteria:**
- Recent searches appear below search bar
- Shows destination name and last search time
- Tap to immediately calculate route
- Swipe to delete individual items

#### US-14.3: Manage Favorite Locations
**As a** user  
**I want to** save locations with custom names  
**So that** I can organize my frequent destinations  

**Acceptance Criteria:**
- Star button to add any location to favorites
- Custom naming (e.g., "Home", "Work", "Mom's Place")
- Favorites accessible from main menu
- Edit/delete favorites in management screen

#### US-14.4: Use Voice Input for Search
**As a** user (especially while moving)  
**I want to** speak my destination  
**So that** I can search hands-free  

**Acceptance Criteria:**
- Microphone icon in search bar
- Uses device's native speech recognition
- Supports Greek and English
- Visual feedback during voice capture

---

### Epic 15: Cultural & POI Layers

#### US-15.1: Explore Archaeological Sites
**As a** tourist  
**I want to** see museums and ancient sites on map  
**So that** I can plan cultural visits  

**Acceptance Criteria:**
- Cultural POI layer toggle in map controls
- Custom icons for museums, ruins, monuments
- Info cards with photos, hours, admission
- Route to POI with nearest bus stop

#### US-15.2: Find Dining & Nightlife
**As a** user  
**I want to** discover restaurants and bars  
**So that** I can plan social outings with transit  

**Acceptance Criteria:**
- POI layer for restaurants, cafes, clubs
- Filter by cuisine type, price range, rating
- Shows current hours and live status (open/closed)
- Route options with late-night bus considerations

#### US-15.3: Locate Parks & Recreation
**As a** user  
**I want to** find green spaces and recreational areas  
**So that** I can enjoy outdoor activities  

**Acceptance Criteria:**
- Layer for parks, beaches, hiking trails
- Shows park facilities (playgrounds, sports fields)
- Walking/biking paths displayed
- Transit options to park entrances

#### US-15.4: Discover Photo Spots
**As a** tourist/photographer  
**I want to** find scenic viewpoints  
**So that** I can capture great photos  

**Acceptance Criteria:**
- Community-curated photo spot markers
- Sample photos for each location
- Best time of day for photography
- Route with minimal walking when carrying equipment

---

### Epic 16: Map Customization

#### US-16.1: Toggle Between Map Providers
**As a** user  
**I want to** switch map styles  
**So that** I can use my preferred visualization  

**Acceptance Criteria:**
- Settings option: OpenStreetMap / Google Maps
- Instant switching without page reload
- State preservation (zoom, position, layers)
- Each provider's attribution displayed

#### US-16.2: Control Map Layers
**As a** user  
**I want to** show/hide layers (traffic, POIs, terrain)  
**So that** I can customize map appearance  

**Acceptance Criteria:**
- Layer control panel with checkboxes
- Traffic layer shows real-time congestion
- POI layer filterable by category
- Terrain/satellite view options

#### US-16.3: Set Route Preferences
**As a** user  
**I want to** choose preferred route types  
**So that** routes match my travel style  

**Acceptance Criteria:**
- Preference settings: fastest/scenic/accessible
- Option to avoid certain route types
- Minimize transfers toggle
- Maximum walking distance slider

#### US-16.4: Change App Language
**As a** user  
**I want to** use the app in my language  
**So that** I can understand all content  

**Acceptance Criteria:**
- Language selector in settings
- Minimum: Greek and English
- All UI text translated (including errors)
- Language preference persists across sessions

---

### Epic 17: Accessibility Features

#### US-17.1: Navigate with Screen Reader
**As a** visually impaired user  
**I want to** use the app with a screen reader  
**So that** I can plan trips independently  

**Acceptance Criteria:**
- All UI elements have ARIA labels
- Semantic HTML structure
- Keyboard navigation support
- Route announcements read aloud

#### US-17.2: Filter Wheelchair-Accessible Routes
**As a** wheelchair user  
**I want to** only see accessible routes  
**So that** I can travel safely  

**Acceptance Criteria:**
- Accessibility filter in route preferences
- Shows only stops with wheelchair access
- Indicates buses with low-floor boarding
- Highlights elevators and ramps on map

#### US-17.3: Adjust Text Size
**As a** user with vision needs  
**I want to** increase text size  
**So that** I can read content comfortably  

**Acceptance Criteria:**
- Text size slider in accessibility settings
- Three preset sizes: small/medium/large
- UI layout adapts to larger text
- Respects system font size preferences

#### US-17.4: Get Haptic Feedback
**As a** user  
**I want to** feel vibrations for important actions  
**So that** I get tactile confirmation  

**Acceptance Criteria:**
- Vibration on: route selected, bus arriving, alert
- Intensity adjustable or disable in settings
- Different patterns for different event types
- Respects system haptic settings

---

## Technical User Stories

### Epic 18: Performance & Optimization

#### US-18.1: Fast App Loading
**As a** user  
**I want to** the app to load in under 3 seconds  
**So that** I can start using it quickly  

**Acceptance Criteria:**
- Initial load time < 3 seconds on 4G
- Lazy loading for non-critical components
- Code splitting for route-based loading
- Performance budget monitoring in CI

#### US-18.2: Smooth Map Interactions
**As a** user  
**I want to** pan and zoom without lag  
**So that** exploring the map is pleasant  

**Acceptance Criteria:**
- Map renders at 60fps during interactions
- Tile loading doesn't block UI thread
- Debounced search on map move
- Virtualization for large marker sets

#### US-18.3: Efficient Memory Usage
**As a** user on older device  
**I want to** the app not to crash or slow down  
**So that** I can use it reliably  

**Acceptance Criteria:**
- Memory usage stays under 150MB on mobile
- Unused map tiles evicted from cache
- React components properly memoized
- No memory leaks in long sessions

#### US-18.4: Minimize Data Consumption
**As a** user with limited data plan  
**I want to** the app to use minimal mobile data  
**So that** I don't exceed my limit  

**Acceptance Criteria:**
- API responses compressed (gzip)
- Images optimized (WebP format)
- Aggressive caching strategy
- Data usage tracking in settings (optional)

---

### Epic 19: Backend Infrastructure (Optional)

#### US-19.1: Secure API Key Management
**As a** developer  
**I want to** API keys stored securely on backend  
**So that** they're not exposed in client code  

**Acceptance Criteria:**
- Environment variables for all keys
- Backend proxies external API calls
- Rate limiting on API endpoints
- Key rotation without client updates

#### US-19.2: Aggregate OASA Data
**As the** system  
**I want to** normalize and cache OASA data  
**So that** frontend requests are faster  

**Acceptance Criteria:**
- Backend caches bus routes and schedules
- Data refreshed every 15 minutes
- Serves unified JSON format
- Handles OASA API downtime gracefully

#### US-19.3: Handle AI Chatbot Requests
**As the** system  
**I want to** process chatbot queries on backend  
**So that** AI logic is centralized  

**Acceptance Criteria:**
- LangChain agents run on Python backend
- WebSocket or SSE for streaming responses
- Context stored in backend session
- Timeout handling for long-running queries

#### US-19.4: Store Usage Analytics
**As a** product manager  
**I want to** track app usage patterns  
**So that** we can improve features  

**Acceptance Criteria:**
- Anonymous usage events logged
- Popular routes and times identified
- Error tracking and reporting
- Privacy-compliant (no PII stored)

---

## Summary

**Total Epics:** 19  
**Total User Stories:** 76

### Story Point Estimates (Planning Poker)
- **Phase 1 (MVP):** ~89 story points (8-10 weeks)
- **Phase 2 (AI):** ~55 story points (6-7 weeks)
- **Phase 3 (UI/UX):** ~68 story points (7-8 weeks)

### Priority Tiers
- **P0 (Must Have for Launch):** US-1.x, US-2.x, US-3.x (Core functionality)
- **P1 (Important):** US-4.x, US-9.x, US-12.x (User experience)
- **P2 (Nice to Have):** US-5.x, US-6.x, US-15.x (AI and enhancements)
- **P3 (Future):** US-19.x, advanced analytics

### Dependencies
- US-2.x requires OASA API access
- US-5.x, US-6.x, US-7.x require backend AI infrastructure
- US-15.x requires Google Places API integration
- US-12.4 requires OASA real-time occupancy data (if available)
