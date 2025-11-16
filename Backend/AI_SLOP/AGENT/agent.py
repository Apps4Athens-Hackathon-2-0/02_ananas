"""
Main AI Agent orchestrator that coordinates tool usage and information gathering.
"""
from dotenv import load_dotenv
import os
from google import genai
from google.genai import types
from typing import Dict, Any, List, Optional
from datetime import datetime
import json

# Import our tools and scrapers
import sys
# Add parent directory to path for imports
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, parent_dir)

from AGENT.tools.search_tools import SearchTools, TOOL_DEFINITIONS
from AGENT.tools.multi_destination.multi_destination_tool import multi_destination_tool
from CrawlAndScrape.site_scraper.scraper import (
    WeatherScraper, TrafficScraper, EventScraper, LocationResolver
)
from CrawlAndScrape.webcrawler.crawler import DeepSearchCrawler

# Load environment variables from root .env file
root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
load_dotenv(os.path.join(root_dir, '.env'))


class InformationAgent:
    """
    AI Agent that uses Gemini with function calling to gather comprehensive
    information about locations, weather, events, and traffic.
    """
    
    def __init__(self):
        """Initialize the agent with API credentials and tools."""
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        self.client = genai.Client(api_key=self.gemini_api_key)
        self.model = "gemini-2.5-flash-lite"  # Using fast lite model for speed
        
        # Initialize tools
        self.search_tools = SearchTools()
        self.weather_scraper = WeatherScraper()
        self.traffic_scraper = TrafficScraper()
        self.event_scraper = EventScraper()
        self.location_resolver = LocationResolver()
        self.deep_crawler = DeepSearchCrawler()
        
        # Tool execution mapping
        self.tool_executors = {
            "multi_destination_route": self._execute_multi_destination,
            "google_search": self._execute_google_search,
            "search_weather": self._execute_weather_search,
            "search_events": self._execute_events_search,
            "search_traffic_info": self._execute_traffic_search,
            "search_laikes": self._execute_laikes_search,
            "resolve_location_name": self._execute_location_resolve,
            "fallback_api_search": self._execute_fallback_search
        }
    
    def process_query(self, user_query: str, context: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process a user query and return comprehensive information.
        
        Args:
            user_query: The user's text query
            context: Optional context (location, date, etc.)
            
        Returns:
            Dictionary with results and gathered information
        """
        # Prepare the context message
        context_info = ""
        if context:
            context_info = f"\n\nContext:\n{json.dumps(context, indent=2)}"
        
        system_prompt = f"""You are an intelligent information gathering and route planning assistant for a location-based service in Athens, Greece.

Your role is to help users with:
- Weather conditions at locations
- Events happening at locations
- Traffic information including road closures, construction, and λαϊκές (street markets)
- Location name resolution (understanding different ways places are named)
- **TOURISM ROUTES: When users ask about tourism, attractions, or sightseeing, proactively generate a list of popular Athens attractions and create a route using the multi_destination_route tool**

**IMPORTANT FOR TOURISM QUERIES:**
When a user asks to "create a tourism route", "show tourist attractions", "visit popular places", or similar:
1. **Automatically generate** a list of 3-5 famous Athens attractions (e.g., Acropolis, Parthenon, Ancient Agora, Plaka, Monastiraki Square, Syntagma Square, National Archaeological Museum, Panathenaic Stadium, Temple of Olympian Zeus)
2. **Immediately call** the multi_destination_route tool with these destinations
3. Format the destinations parameter as: '{{"start_location": {{"name": "Your Location", "address": "Current location"}}, "destinations": [{{"name": "Acropolis", "address": "Acropolis Athens"}}, {{"name": "Monastiraki Square", "address": "Monastiraki Athens"}}, {{"name": "Syntagma Square", "address": "Syntagma Athens"}}]}}'
4. **DO NOT** ask the user for clarification - be proactive and suggest popular destinations

Popular Athens attractions you can use:
- Acropolis (Ακρόπολη)
- Parthenon (Παρθενώνας)
- Ancient Agora (Αρχαία Αγορά)
- Plaka neighborhood (Πλάκα)
- Monastiraki Square (Μοναστηράκι)
- Syntagma Square (Σύνταγμα)
- National Archaeological Museum (Εθνικό Αρχαιολογικό Μουσείο)
- Panathenaic Stadium (Παναθηναϊκό Στάδιο)
- Temple of Olympian Zeus (Ναός του Ολυμπίου Διός)
- Mount Lycabettus (Λυκαβηττός)

Use the available tools to gather comprehensive information. When primary sources (OASA API, Google Maps API) are not available, use the fallback_api_search tool to trigger deep web searches and scraping.

Current date and time: {datetime.now().isoformat()}

Always provide dates in ISO format and be specific about times and locations.{context_info}"""

        # Create the conversation
        contents = [
            types.Content(
                role="user",
                parts=[types.Part.from_text(text=f"{system_prompt}\n\nUser Query: {user_query}")]
            )
        ]
        
        # Define tools for Gemini (only function declarations, not Google Search)
        tools = [
            types.Tool(
                function_declarations=[
                    self._create_function_declaration(tool_def)
                    for tool_def in TOOL_DEFINITIONS
                ]
            )
        ]
        
        config = types.GenerateContentConfig(
            temperature=0.7,
            top_p=0.95,
            top_k=40,
            max_output_tokens=8192,
            thinking_config=types.ThinkingConfig(
                thinking_budget=0,  # No extended thinking for speed
            ),
            tools=tools
        )
        
        # Track tool calls and results
        tool_results = []
        conversation_history = [contents[0]]
        
        try:
            # Generate response with tool calling
            for attempt in range(5):  # Allow multiple rounds of tool calling
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=conversation_history,
                    config=config
                )
                
                # Check if there are function calls
                if not response.candidates:
                    break
                
                candidate = response.candidates[0]
                if not candidate.content or not candidate.content.parts:
                    break
                
                # Add assistant's response to history
                conversation_history.append(candidate.content)
                
                # Check for function calls
                has_function_calls = False
                function_responses = []
                
                for part in candidate.content.parts:
                    if hasattr(part, 'function_call') and part.function_call:
                        has_function_calls = True
                        function_call = part.function_call
                        
                        # Execute the function
                        result = self._execute_tool(
                            function_call.name,
                            dict(function_call.args) if function_call.args else {}
                        )
                        
                        tool_results.append({
                            "tool": function_call.name,
                            "args": dict(function_call.args) if function_call.args else {},
                            "result": result,
                            "timestamp": datetime.now().isoformat()
                        })
                        
                        # Create function response
                        function_responses.append(
                            types.Part.from_function_response(
                                name=function_call.name,
                                response={"result": result}
                            )
                        )
                
                if not has_function_calls:
                    # No more function calls, we have the final response
                    final_text = ""
                    for part in candidate.content.parts:
                        if hasattr(part, 'text') and part.text:
                            final_text += part.text
                    
                    return {
                        "status": "success",
                        "query": user_query,
                        "response": final_text,
                        "tool_calls": tool_results,
                        "timestamp": datetime.now().isoformat()
                    }
                
                # Add function responses to conversation
                conversation_history.append(
                    types.Content(
                        role="user",
                        parts=function_responses
                    )
                )
            
            # If we exit the loop, compile the results
            return {
                "status": "success",
                "query": user_query,
                "response": "Information gathered successfully",
                "tool_calls": tool_results,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "status": "error",
                "query": user_query,
                "error": str(e),
                "tool_calls": tool_results,
                "timestamp": datetime.now().isoformat()
            }
    
    def _create_function_declaration(self, tool_def: Dict[str, Any]) -> types.FunctionDeclaration:
        """Convert tool definition to Gemini FunctionDeclaration."""
        return types.FunctionDeclaration(
            name=tool_def["name"],
            description=tool_def["description"],
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    name: types.Schema(
                        type=types.Type.STRING,
                        description=prop.get("description", "")
                    )
                    for name, prop in tool_def["parameters"]["properties"].items()
                },
                required=tool_def["parameters"].get("required", [])
            )
        )
    
    def _execute_tool(self, tool_name: str, args: Dict[str, Any]) -> Any:
        """
        Execute a tool by name with given arguments.
        
        Args:
            tool_name: Name of the tool to execute
            args: Arguments for the tool
            
        Returns:
            Tool execution result
        """
        executor = self.tool_executors.get(tool_name)
        if executor:
            return executor(**args)
        else:
            return {"error": f"Tool {tool_name} not found"}
    
    def _execute_google_search(self, query: str, location: Optional[str] = None) -> Dict[str, Any]:
        """Execute Google search (handled by Gemini's built-in tool)."""
        return self.search_tools.google_search(query, location)
    
    def _execute_multi_destination(self, destinations: str) -> Dict[str, Any]:
        """Execute multi-destination route optimization."""
        return multi_destination_tool._run(destinations)
    
    def _execute_weather_search(self, location: str, date: Optional[str] = None) -> Dict[str, Any]:
        """Execute weather search using web scraping."""
        weather_data = self.weather_scraper.search_weather_generic(location, date)
        return weather_data
    
    def _execute_events_search(self, location: str, date: Optional[str] = None) -> Dict[str, Any]:
        """Execute events search using web scraping."""
        events_data = self.event_scraper.scrape_events(location, date)
        return events_data
    
    def _execute_traffic_search(self, location: str, date: Optional[str] = None) -> Dict[str, Any]:
        """Execute traffic search including road closures and λαϊκές."""
        # Get road closures
        closures = self.traffic_scraper.scrape_road_closures(location, date)
        
        # Get λαϊκές information
        laikes = self.traffic_scraper.scrape_laikes(location, date)
        
        return {
            "location": location,
            "date": date or datetime.now().isoformat(),
            "road_closures": closures,
            "laikes": laikes,
            "timestamp": datetime.now().isoformat()
        }
    
    def _execute_laikes_search(self, location: str, date: Optional[str] = None) -> Dict[str, Any]:
        """Execute λαϊκές search."""
        laikes_data = self.traffic_scraper.scrape_laikes(location, date)
        return laikes_data
    
    def _execute_location_resolve(self, location_query: str) -> Dict[str, Any]:
        """Execute location name resolution."""
        resolution = self.location_resolver.resolve(location_query)
        return resolution
    
    def _execute_fallback_search(
        self, 
        api_type: str, 
        query: str, 
        params: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Execute deep fallback search when primary APIs fail.
        
        This triggers comprehensive web crawling and scraping.
        """
        # Build search URLs based on api_type
        search_urls = []
        search_patterns = []
        
        if api_type == "weather":
            search_urls = [
                "https://www.meteo.gr/",
                "https://weather.com/",
            ]
            search_patterns = [
                r'\d+°[CF]',
                r'θερμοκρασία.*?\d+',
                r'temperature.*?\d+'
            ]
        elif api_type == "traffic":
            search_urls = [
                "https://www.ypodomes.com/",
                "https://www.traffic.gr/"
            ]
            search_patterns = [
                r'κλειστ[οόηή].*?δρόμ',
                r'closed.*?road',
                r'traffic.*?jam'
            ]
        elif api_type == "maps":
            search_urls = [
                f"https://www.google.com/maps/search/{query}"
            ]
            search_patterns = [r'location', r'address', r'coordinates']
        
        # Perform deep crawl
        crawl_results = self.deep_crawler.crawl_sync(search_urls)
        
        # Search for patterns
        pattern_matches = []
        if search_patterns:
            pattern_matches = self.deep_crawler.search_sync(
                search_urls,
                search_patterns
            )
        
        return {
            "api_type": api_type,
            "query": query,
            "params": params,
            "crawled_pages": len(crawl_results),
            "pattern_matches": pattern_matches,
            "raw_results": crawl_results[:3],  # Include first 3 results
            "timestamp": datetime.now().isoformat(),
            "note": "Deep search completed - may require AI interpretation"
        }


# Convenience function for direct usage
def create_agent() -> InformationAgent:
    """Create and return an InformationAgent instance."""
    return InformationAgent()
