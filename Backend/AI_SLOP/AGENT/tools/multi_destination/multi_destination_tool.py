"""
Multi-destination route optimization tool for AI Agent
Optimizes routes through multiple destinations using OASA real-time data
"""

import os
import requests
from typing import Dict, Any, List


class MultiDestinationTool:
    """Tool for optimizing routes through multiple destinations"""
    
    def __init__(self):
        self.backend_url = os.getenv("NEXT_PUBLIC_BACKEND_URL", "http://localhost:8000")
        if not self.backend_url.endswith('/api'):
            self.backend_url = f"{self.backend_url}/api"
    
    @property
    def name(self) -> str:
        return "multi_destination_route"
    
    @property
    def description(self) -> str:
        return """Optimizes a route through multiple destinations. 
        Use this when the user mentions multiple places they want to visit or things they want to do.
        Example: "I want to visit the Acropolis, then Monastiraki, then Syntagma"
        
        Input should be a JSON object with:
        - start_location: {name, address} - Starting point (can be "Your Location")
        - destinations: [{name, address}, ...] - List of places to visit
        - departure_time: (optional) ISO format datetime
        
        Returns optimized route order, total time, distance, and step-by-step directions with OASA real-time data."""
    
    def _run(self, query: str) -> str:
        """Execute the multi-destination route optimization"""
        try:
            # Parse the query to extract locations
            import json
            
            # Try to parse as JSON first
            try:
                data = json.loads(query)
            except:
                # If not JSON, try to extract from natural language
                data = self._parse_natural_language(query)
            
            # Build the request
            request_data = {
                "start_location": data.get("start_location", {
                    "name": "Your Location",
                    "address": "Current GPS location"
                }),
                "destinations": data.get("destinations", []),
                "mode": "transit"
            }
            
            if "departure_time" in data:
                request_data["departure_time"] = data["departure_time"]
            
            # Call the backend API
            response = requests.post(
                f"{self.backend_url}/optimize-route",
                json=request_data,
                timeout=60
            )
            
            if response.status_code == 200:
                result = response.json()
                return self._format_response(result)
            else:
                return f"❌ Error: {response.status_code} - {response.text}"
                
        except Exception as e:
            return f"❌ Error optimizing multi-destination route: {str(e)}"
    
    def _parse_natural_language(self, query: str) -> Dict[str, Any]:
        """Parse natural language query to extract locations"""
        # Simple parsing - extract location names
        # This is a basic implementation; you can enhance it with NLP
        
        destinations = []
        
        # Common separators
        for separator in [" then ", " and then ", ", then ", " after ", " to "]:
            if separator in query.lower():
                parts = query.lower().split(separator)
                for part in parts[1:]:  # Skip first part (usually "I want to visit...")
                    # Clean up the part
                    location = part.strip().strip(".,!?")
                    if location and len(location) > 2:
                        destinations.append({
                            "name": location.title(),
                            "address": location
                        })
        
        # If no separators found, try to find location names
        if not destinations:
            # Extract quoted strings or capitalized words
            import re
            quoted = re.findall(r'"([^"]*)"', query)
            if quoted:
                destinations = [{"name": loc, "address": loc} for loc in quoted]
        
        return {
            "start_location": {
                "name": "Your Location",
                "address": "Current GPS location"
            },
            "destinations": destinations
        }
    
    def _format_response(self, result: Dict[str, Any]) -> str:
        """Format the API response for the AI agent"""
        output = []
        
        output.append("🗺️ **Optimized Multi-Destination Route**\n")
        output.append(f"📍 **Route Order:** {' → '.join(result['optimized_order'])}\n")
        output.append(f"⏱️ **Total Duration:** {result['total_duration']} minutes")
        output.append(f"📏 **Total Distance:** {result['total_distance']:.2f} km")
        output.append(f"🕐 **Departure:** {result['departure_time']}")
        output.append(f"🎯 **Arrival:** {result['overall_eta']}\n")
        
        if result.get('uses_real_time_oasa'):
            output.append("✅ **Using OASA Real-Time Data**\n")
        
        output.append("**Step-by-Step Directions:**\n")
        
        for step in result['steps']:
            if step['travel_mode'] == 'TRANSIT':
                transit = step['transit_details']
                line_name = f"{transit['line']['vehicle']} {transit['line']['short_name']}"
                
                if step.get('oasa_real_time'):
                    oasa = step['oasa_real_time']
                    output.append(
                        f"{step['step_number']}. 🚌 Take {line_name} "
                        f"(Departs in {oasa['minutes_until_departure']} min at {oasa['actual_departure_time']})"
                    )
                else:
                    output.append(
                        f"{step['step_number']}. 🚌 Take {line_name} "
                        f"at {transit['departure_time']}"
                    )
                
                output.append(f"   From: {transit['departure_stop']['name']}")
                output.append(f"   To: {transit['arrival_stop']['name']}")
                output.append(f"   Duration: {step['duration_text']}\n")
            
            elif step['travel_mode'] == 'WALKING':
                output.append(
                    f"{step['step_number']}. 🚶 Walk {step['distance_text']} "
                    f"({step['duration_text']})\n"
                )
        
        output.append(f"\n✅ Checked {result['alternative_routes_checked']} possible routes")
        
        return "\n".join(output)
    
    async def _arun(self, query: str) -> str:
        """Async version (not implemented, falls back to sync)"""
        return self._run(query)


# Create singleton instance
multi_destination_tool = MultiDestinationTool()
