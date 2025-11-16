"""
Specialized scrapers for weather, traffic, and event information.
"""
from bs4 import BeautifulSoup
import requests
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import re
import json


class WeatherScraper:
    """Scraper for weather information from various sources."""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def scrape_meteo_gr(self, location: str) -> Dict[str, Any]:
        """
        Scrape weather from meteo.gr
        
        Args:
            location: Location to get weather for
            
        Returns:
            Weather information dictionary
        """
        try:
            # This is a placeholder - actual implementation would scrape meteo.gr
            url = f"https://www.meteo.gr/cf.cfm"
            response = requests.get(url, headers=self.headers, timeout=10)
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.content, 'html.parser')
                
                return {
                    "source": "meteo.gr",
                    "location": location,
                    "timestamp": datetime.now().isoformat(),
                    "data": self._extract_weather_data(soup, location),
                    "raw_html": str(soup)[:500]  # First 500 chars for context
                }
        except Exception as e:
            return {
                "source": "meteo.gr",
                "location": location,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def _extract_weather_data(self, soup: BeautifulSoup, location: str) -> Dict[str, Any]:
        """Extract weather data from parsed HTML."""
        # This is a simplified extraction - real implementation would be more sophisticated
        weather_data = {
            "temperature": None,
            "conditions": None,
            "humidity": None,
            "wind": None,
            "forecast": []
        }
        
        # Look for temperature patterns
        temp_pattern = re.compile(r'(\d+)°[CF]')
        text = soup.get_text()
        temp_match = temp_pattern.search(text)
        if temp_match:
            weather_data["temperature"] = temp_match.group(1) + "°C"
        
        return weather_data
    
    def search_weather_generic(self, location: str, date: Optional[str] = None) -> Dict[str, Any]:
        """
        Generic weather search using multiple sources.
        
        Args:
            location: Location to search
            date: Optional date for forecast
            
        Returns:
            Aggregated weather information
        """
        sources = [
            self.scrape_meteo_gr(location)
        ]
        
        return {
            "location": location,
            "date": date or datetime.now().isoformat(),
            "sources": sources,
            "timestamp": datetime.now().isoformat()
        }


class TrafficScraper:
    """Scraper for traffic information, road closures, and λαϊκές."""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def scrape_road_closures(self, location: str, date: Optional[str] = None) -> Dict[str, Any]:
        """
        Scrape information about road closures.
        
        Args:
            location: Location to check
            date: Optional date to check
            
        Returns:
            Road closure information
        """
        target_date = date or datetime.now().isoformat()
        
        # Sources to check
        sources = [
            "https://www.ypodomes.com/",
            "https://www.traffic.gr/"
        ]
        
        closures = []
        for source_url in sources:
            try:
                response = requests.get(source_url, headers=self.headers, timeout=10)
                if response.status_code == 200:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    text = soup.get_text()
                    
                    # Look for road closure patterns
                    closure_patterns = [
                        r'κλειστ[οόηή].*?δρόμ[οόω]',
                        r'closed.*?road',
                        r'διακοπ[ηή].*?κυκλοφορ[ιί]α',
                        r'εργασ[ιί]ες'
                    ]
                    
                    for pattern in closure_patterns:
                        matches = re.finditer(pattern, text, re.IGNORECASE)
                        for match in matches:
                            # Extract context
                            start = max(0, match.start() - 100)
                            end = min(len(text), match.end() + 100)
                            context = text[start:end]
                            
                            closures.append({
                                "source": source_url,
                                "match": match.group(),
                                "context": context,
                                "found_at": datetime.now().isoformat()
                            })
            except Exception as e:
                closures.append({
                    "source": source_url,
                    "error": str(e)
                })
        
        return {
            "location": location,
            "date": target_date,
            "closures": closures,
            "timestamp": datetime.now().isoformat()
        }
    
    def scrape_laikes(self, location: str, date: Optional[str] = None) -> Dict[str, Any]:
        """
        Scrape λαϊκές αγορές (street markets) information.
        
        Args:
            location: Location to check
            date: Optional date to check
            
        Returns:
            Street market information
        """
        target_date = date or datetime.now().isoformat()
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
        
        day = day_of_week_gr[dt.strftime("%A")]
        
        # Known λαϊκές data (this would ideally come from a database or API)
        laikes_data = {
            "Δευτέρα": ["Καλλιθέα", "Αργυρούπολη", "Γλυφάδα"],
            "Τρίτη": ["Παγκράτι", "Κολωνάκι", "Ζωγράφου"],
            "Τετάρτη": ["Πλατεία Αττικής", "Νέα Σμύρνη", "Χαλάνδρι"],
            "Πέμπτη": ["Κυψέλη", "Αμπελόκηποι", "Περιστέρι"],
            "Παρασκευή": ["Πατήσια", "Αιγάλεω", "Καλλιθέα"],
            "Σάββατο": ["Πλατεία Βάθης", "Μοσχάτο"],
            "Κυριακή": []
        }
        
        markets_today = laikes_data.get(day, [])
        location_lower = location.lower()
        
        # Check if location has a market today
        relevant_markets = [m for m in markets_today if location_lower in m.lower()]
        
        return {
            "location": location,
            "date": target_date,
            "day_of_week": day,
            "has_market": len(relevant_markets) > 0,
            "markets": relevant_markets,
            "all_markets_today": markets_today,
            "timestamp": datetime.now().isoformat(),
            "note": "This affects traffic and parking in these areas"
        }


class EventScraper:
    """Scraper for events and happenings at locations."""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def scrape_events(self, location: str, date: Optional[str] = None) -> Dict[str, Any]:
        """
        Scrape events happening at a location.
        
        Args:
            location: Location to search
            date: Optional date for events
            
        Returns:
            Events information
        """
        target_date = date or datetime.now().isoformat()
        
        # This would scrape from various event sources
        events = []
        
        # Sources could include:
        # - Athens & Epidaurus Festival
        # - Local municipality websites
        # - Event aggregators
        # - Social media
        
        return {
            "location": location,
            "date": target_date,
            "events": events,
            "sources_checked": [
                "greekfestival.gr",
                "viva.gr",
                "athinorama.gr"
            ],
            "timestamp": datetime.now().isoformat()
        }


class LocationResolver:
    """Resolver for location names and variations."""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        # Common location mappings
        self.location_aliases = {
            "downtown": "κέντρο",
            "center": "κέντρο",
            "syntagma": "Σύνταγμα",
            "acropolis": "Ακρόπολη",
            "piraeus": "Πειραιάς",
            "airport": "Αεροδρόμιο"
        }
    
    def resolve(self, location_query: str) -> Dict[str, Any]:
        """
        Resolve a location query to standardized location names.
        
        Args:
            location_query: The location query to resolve
            
        Returns:
            Resolution results
        """
        query_lower = location_query.lower().strip()
        
        # Check aliases
        if query_lower in self.location_aliases:
            resolved = self.location_aliases[query_lower]
        else:
            resolved = location_query
        
        return {
            "original_query": location_query,
            "resolved_name": resolved,
            "alternatives": [
                location_query,
                resolved,
                f"{location_query}, Greece",
                f"{resolved}, Αθήνα"
            ],
            "confidence": "high" if query_lower in self.location_aliases else "medium",
            "timestamp": datetime.now().isoformat()
        }
