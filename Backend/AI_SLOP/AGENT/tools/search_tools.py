"""
Search tools for the AI agent to gather information from various sources.
"""
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import json


class SearchTools:
    """Collection of search and information gathering tools."""
    
    @staticmethod
    def google_search(query: str, location: Optional[str] = None) -> Dict[str, Any]:
        """
        Perform a Google search for general information.
        
        Args:
            query: The search query
            location: Optional location context for the search
            
        Returns:
            Dictionary with search results
        """
        # This will be handled by Gemini's built-in Google Search tool
        return {
            "tool": "google_search",
            "query": query,
            "location": location,
            "timestamp": datetime.now().isoformat()
        }
    
    @staticmethod
    def search_weather(location: str, date: Optional[str] = None) -> Dict[str, Any]:
        """
        Search for weather information at a specific location.
        
        Args:
            location: The location to get weather for
            date: Optional date for weather forecast (ISO format)
            
        Returns:
            Dictionary with weather information request
        """
        target_date = date if date else datetime.now().isoformat()
        
        return {
            "tool": "search_weather",
            "location": location,
            "date": target_date,
            "query": f"weather in {location} on {target_date}",
            "sources_to_check": [
                f"https://www.meteo.gr/",
                f"weather {location}",
                f"πρόγνωση καιρού {location}"
            ]
        }
    
    @staticmethod
    def search_events(location: str, date: Optional[str] = None) -> Dict[str, Any]:
        """
        Search for events happening at a location.
        
        Args:
            location: The location to search events for
            date: Optional date for events (ISO format)
            
        Returns:
            Dictionary with events search request
        """
        target_date = date if date else datetime.now().isoformat()
        
        return {
            "tool": "search_events",
            "location": location,
            "date": target_date,
            "query": f"events in {location} on {target_date}",
            "sources_to_check": [
                f"events {location} {target_date}",
                f"εκδηλώσεις {location}",
                f"what's happening in {location}"
            ]
        }
    
    @staticmethod
    def search_traffic_info(location: str, date: Optional[str] = None) -> Dict[str, Any]:
        """
        Search for traffic information including road closures and construction.
        
        Args:
            location: The location to get traffic info for
            date: Optional date (ISO format)
            
        Returns:
            Dictionary with traffic information request
        """
        target_date = date if date else datetime.now().isoformat()
        dt = datetime.fromisoformat(target_date.replace('Z', '+00:00'))
        
        return {
            "tool": "search_traffic",
            "location": location,
            "date": target_date,
            "day_of_week": dt.strftime("%A"),
            "sources_to_check": [
                f"traffic {location}",
                f"κυκλοφορία {location}",
                f"κλειστοί δρόμοι {location}",
                f"road closures {location}",
                "https://www.ypodomes.com/",
                "traffic.gr"
            ]
        }
    
    @staticmethod
    def search_laikes(location: str, date: Optional[str] = None) -> Dict[str, Any]:
        """
        Search for λαϊκές αγορές (street markets) information.
        
        Args:
            location: The location to search for markets
            date: Optional date (ISO format)
            
        Returns:
            Dictionary with λαϊκές search request
        """
        target_date = date if date else datetime.now().isoformat()
        dt = datetime.fromisoformat(target_date.replace('Z', '+00:00'))
        day_of_week_gr = {
            "Monday": "Δευτέρα",
            "Tuesday": "Τρίτη",
            "Wednesday": "Τετάρτη",
            "Thursday": "Πέμπτη",
            "Friday": "Παρασκευή",
            "Saturday": "Σάββατο",
            "Sunday": "Κυριακή"
        }
        
        return {
            "tool": "search_laikes",
            "location": location,
            "date": target_date,
            "day_of_week": dt.strftime("%A"),
            "day_of_week_greek": day_of_week_gr[dt.strftime("%A")],
            "sources_to_check": [
                f"λαϊκές αγορές {location}",
                f"λαϊκή {location} {day_of_week_gr[dt.strftime('%A')]}",
                "λαϊκές αγορές Αθήνα",
                "street markets Athens"
            ]
        }
    
    @staticmethod
    def resolve_location_name(location_query: str) -> Dict[str, Any]:
        """
        Resolve different ways a location might be named or spelled.
        
        Args:
            location_query: The location query to resolve
            
        Returns:
            Dictionary with location resolution request
        """
        return {
            "tool": "resolve_location",
            "query": location_query,
            "search_variations": [
                location_query,
                f"{location_query} Greece",
                f"{location_query} Αθήνα",
                f"where is {location_query}",
                f"location {location_query}"
            ]
        }
    
    @staticmethod
    def fallback_api_search(api_type: str, query: str, params: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Fallback tool to search external APIs when primary sources fail.
        
        Args:
            api_type: Type of API to search (weather, maps, traffic, etc.)
            query: The search query
            params: Additional parameters for the API
            
        Returns:
            Dictionary with API search request
        """
        return {
            "tool": "fallback_api_search",
            "api_type": api_type,
            "query": query,
            "params": params or {},
            "timestamp": datetime.now().isoformat(),
            "note": "This will trigger deep web search and scraping"
        }


# Tool definitions for Gemini function calling
TOOL_DEFINITIONS = [
    {
        "name": "multi_destination_route",
        "description": "Optimizes a route through multiple destinations using OASA real-time data. Use this when the user mentions multiple places they want to visit. Example: 'I want to visit the Acropolis, then Monastiraki, then Syntagma'. Returns optimized route order, total time, distance, and step-by-step directions.",
        "parameters": {
            "type": "object",
            "properties": {
                "destinations": {
                    "type": "string",
                    "description": "JSON string with start_location and destinations array. Example: '{\"start_location\": {\"name\": \"Your Location\", \"address\": \"Current GPS location\"}, \"destinations\": [{\"name\": \"Acropolis\", \"address\": \"Acropolis Athens\"}, {\"name\": \"Monastiraki\", \"address\": \"Monastiraki Square Athens\"}]}'"
                }
            },
            "required": ["destinations"]
        }
    },
    {
        "name": "google_search",
        "description": "Search Google for general information about any topic",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query"
                },
                "location": {
                    "type": "string",
                    "description": "Optional location context for the search"
                }
            },
            "required": ["query"]
        }
    },
    {
        "name": "search_weather",
        "description": "Search for weather information at a specific location and date",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "The location to get weather for"
                },
                "date": {
                    "type": "string",
                    "description": "Optional date in ISO format (YYYY-MM-DD)"
                }
            },
            "required": ["location"]
        }
    },
    {
        "name": "search_events",
        "description": "Search for events happening at a specific location and date",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "The location to search events for"
                },
                "date": {
                    "type": "string",
                    "description": "Optional date in ISO format (YYYY-MM-DD)"
                }
            },
            "required": ["location"]
        }
    },
    {
        "name": "search_traffic_info",
        "description": "Search for traffic information including road closures, construction, and λαϊκές that affect traffic",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "The location to get traffic info for"
                },
                "date": {
                    "type": "string",
                    "description": "Optional date in ISO format (YYYY-MM-DD)"
                }
            },
            "required": ["location"]
        }
    },
    {
        "name": "search_laikes",
        "description": "Search for λαϊκές αγορές (street markets) at a location on a specific day",
        "parameters": {
            "type": "object",
            "properties": {
                "location": {
                    "type": "string",
                    "description": "The location to search for markets"
                },
                "date": {
                    "type": "string",
                    "description": "Optional date in ISO format (YYYY-MM-DD)"
                }
            },
            "required": ["location"]
        }
    },
    {
        "name": "resolve_location_name",
        "description": "Resolve different ways a location might be named, spelled, or referred to",
        "parameters": {
            "type": "object",
            "properties": {
                "location_query": {
                    "type": "string",
                    "description": "The location query to resolve"
                }
            },
            "required": ["location_query"]
        }
    },
    {
        "name": "fallback_api_search",
        "description": "Deep search using external APIs and web scraping when primary sources fail. Use this for hard-to-find information.",
        "parameters": {
            "type": "object",
            "properties": {
                "api_type": {
                    "type": "string",
                    "description": "Type of information needed: weather, maps, traffic, events, etc."
                },
                "query": {
                    "type": "string",
                    "description": "The search query"
                },
                "params": {
                    "type": "object",
                    "description": "Additional parameters as key-value pairs"
                }
            },
            "required": ["api_type", "query"]
        }
    }
]
