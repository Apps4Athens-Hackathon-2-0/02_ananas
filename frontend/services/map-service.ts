// =============================================================================
// MAP SERVICE - Handles Route Optimization and OASA Integration
// =============================================================================

import { apiClient, RouteRequest, RouteResponse, Location } from './api-client';

class MapService {
  private initialized = false;
  private currentPolylines: google.maps.Polyline[] = [];
  private currentMarkers: google.maps.Marker[] = [];

  async initialize(): Promise<void> {
    if (this.initialized) {
      return;
    }

    console.log('🗺️ Initializing Map Service...');
    const connected = await apiClient.testConnection();
    
    if (connected) {
      this.initialized = true;
      console.log('✅ Map Service initialized');
    } else {
      throw new Error('Failed to connect to backend');
    }
  }

  /**
   * Clear all polylines and markers from the map
   */
  private clearMap(): void {
    // Clear all polylines
    this.currentPolylines.forEach(polyline => polyline.setMap(null));
    this.currentPolylines = [];
    
    // Clear all markers
    this.currentMarkers.forEach(marker => marker.setMap(null));
    this.currentMarkers = [];
    
    console.log('🗑️ Cleared previous route from map');
  }

  /**
   * Optimize route with Google Maps + OASA real-time data
   */
  async optimizeRoute(
    startLocation: Location,
    destinations: Location[],
    options?: {
      departureTime?: Date;
      arrivalTime?: Date;
      mode?: 'transit' | 'driving' | 'walking' | 'bicycling';
      alternatives?: boolean;
    }
  ): Promise<RouteResponse | { alternatives: RouteResponse[] } | null> {
    await this.initialize();

    const request: RouteRequest = {
      start_location: startLocation,
      destinations: destinations,
      mode: options?.mode || 'transit',
    };

    if (options?.departureTime) {
      request.departure_time = options.departureTime.toISOString();
    }

    if (options?.arrivalTime) {
      request.arrival_time = options.arrivalTime.toISOString();
    }

    console.log('🚀 Requesting route optimization...', request);
    
    try {
      const response = await apiClient.optimizeRoute(request, options?.alternatives || false);
      
      if (response) {
        console.log('✅ Route optimized:', response);
        return response;
      } else {
        console.error('❌ Route optimization failed');
        return null;
      }
    } catch (error) {
      console.error('❌ Route optimization error:', error);
      return null;
    }
  }

  /**
   * Test OASA API connection
   */
  async testOASA(): Promise<any> {
    await this.initialize();
    return apiClient.testOASA();
  }

  /**
   * Get static schedule for a bus line
   */
  async getSchedule(lineName: string): Promise<any> {
    await this.initialize();
    return apiClient.getSchedule(lineName);
  }

  /**
   * Convert address to coordinates (geocoding)
   */
  async geocodeAddress(address: string): Promise<Location | null> {
    if (!address || address.trim() === '') {
      return null;
    }
    
    // Return location object - backend will handle geocoding
    return {
      name: address.trim(),
      address: address.trim(),
    };
  }

  /**
   * Get current location from browser
   */
  async getCurrentLocation(): Promise<Location | null> {
    return new Promise((resolve) => {
      if (!navigator.geolocation) {
        console.error('❌ Geolocation not supported');
        resolve(null);
        return;
      }

      navigator.geolocation.getCurrentPosition(
        (position) => {
          resolve({
            name: 'Your Location',
            address: 'Current GPS position',
            lat: position.coords.latitude,
            lng: position.coords.longitude,
          });
        },
        (error) => {
          console.error('❌ Geolocation error:', error);
          resolve(null);
        },
        {
          enableHighAccuracy: true,
          timeout: 10000,
          maximumAge: 0
        }
      );
    });
  }

  /**
   * Helper function to decode Google polyline
   */
  private decodePolyline(encoded: string): google.maps.LatLngLiteral[] {
    const poly: google.maps.LatLngLiteral[] = [];
    let index = 0;
    const len = encoded.length;
    let lat = 0;
    let lng = 0;

    while (index < len) {
      let b;
      let shift = 0;
      let result = 0;
      do {
        b = encoded.charCodeAt(index++) - 63;
        result |= (b & 0x1f) << shift;
        shift += 5;
      } while (b >= 0x20);
      const dlat = (result & 1) !== 0 ? ~(result >> 1) : result >> 1;
      lat += dlat;

      shift = 0;
      result = 0;
      do {
        b = encoded.charCodeAt(index++) - 63;
        result |= (b & 0x1f) << shift;
        shift += 5;
      } while (b >= 0x20);
      const dlng = (result & 1) !== 0 ? ~(result >> 1) : result >> 1;
      lng += dlng;

      poly.push({ lat: lat / 1e5, lng: lng / 1e5 });
    }
    return poly;
  }

  /**
   * Get color for travel mode (Google Maps style)
   */
  private getModeColor(travelMode: string): string {
    switch (travelMode?.toUpperCase()) {
      case 'WALKING':
        return '#FF8C00'; // Orange for walking
      case 'TRANSIT':
        return '#4285F4'; // Blue for transit
      case 'DRIVING':
        return '#5B5B5B'; // Gray for driving
      case 'BICYCLING':
        return '#0F9D58'; // Green for bicycling
      default:
        return '#4285F4'; // Default blue
    }
  }

  /**
   * Get transit line color (Google Maps style)
   */
  private getTransitLineColor(step: any): string {
    // Check if step has transit details with line color
    if (step.transit_details?.line?.color) {
      return `#${step.transit_details.line.color}`;
    }
    
    // Check for OASA line color
    if (step.oasa_real_time?.line_color) {
      return step.oasa_real_time.line_color;
    }
    
    // Default transit color based on vehicle type
    const vehicleType = step.transit_details?.line?.vehicle?.type;
    switch (vehicleType) {
      case 'BUS':
        return '#4285F4'; // Blue for buses
      case 'SUBWAY':
      case 'METRO_RAIL':
        return '#34A853'; // Green for metro
      case 'TRAM':
        return '#EA4335'; // Red for tram
      case 'RAIL':
      case 'HEAVY_RAIL':
        return '#5B5B5B'; // Gray for rail
      default:
        return '#4285F4'; // Default blue
    }
  }

  /**
   * Display route on Google Map
   */
  displayRouteOnMap(map: google.maps.Map, route: RouteResponse): void {
    console.log('🗺️ Displaying route on map', route);
    
    if (!route || !route.steps || route.steps.length === 0) {
      console.warn('⚠️ No route steps to display');
      return;
    }

    // Clear previous route FIRST
    this.clearMap();
    
    const bounds = new google.maps.LatLngBounds();

    // Draw each step as a separate colored segment
    route.steps.forEach((step, index) => {
      const path: google.maps.LatLngLiteral[] = [];
      
      // Try to use polyline first for accurate path
      if (step.polyline && step.polyline.points) {
        try {
          const decodedPoints = this.decodePolyline(step.polyline.points);
          path.push(...decodedPoints);
          console.log(`📍 Decoded ${decodedPoints.length} points from polyline for step ${index + 1}`);
        } catch (error) {
          console.warn(`⚠️ Failed to decode polyline for step ${index + 1}:`, error);
        }
      } else {
        // Fallback to start/end locations
        const startLoc = step.start_location || (step as any).start_loc;
        const endLoc = step.end_location || (step as any).end_loc;
        
        if (startLoc && startLoc.lat && startLoc.lng) {
          path.push(startLoc);
        }
        if (endLoc && endLoc.lat && endLoc.lng) {
          path.push(endLoc);
        }
      }

      if (path.length > 0) {
        // Get color based on travel mode
        let strokeColor: string;
        if (step.travel_mode === 'TRANSIT') {
          strokeColor = this.getTransitLineColor(step);
        } else {
          strokeColor = this.getModeColor(step.travel_mode);
        }

        // Create polyline for this step
        const polyline = new google.maps.Polyline({
          path: path,
          geodesic: true,
          strokeColor: strokeColor,
          strokeOpacity: 0.9,
          strokeWeight: step.travel_mode === 'WALKING' ? 5 : 6,
          map: map
        });
        
        // Track polyline for cleanup
        this.currentPolylines.push(polyline);

        // Add to bounds
        path.forEach(point => bounds.extend(point));

        // Add markers for transit stations
        if (step.travel_mode === 'TRANSIT' && step.transit_details) {
          // Departure station marker
          if (step.transit_details.departure_stop) {
            const depMarker = new google.maps.Marker({
              position: step.start_location,
              map: map,
              title: step.transit_details.departure_stop.name,
              icon: {
                path: google.maps.SymbolPath.CIRCLE,
                scale: 6,
                fillColor: strokeColor,
                fillOpacity: 1,
                strokeColor: '#fff',
                strokeWeight: 2
              }
            });
            this.currentMarkers.push(depMarker);
          }
          
          // Arrival station marker
          if (step.transit_details.arrival_stop) {
            const arrMarker = new google.maps.Marker({
              position: step.end_location,
              map: map,
              title: step.transit_details.arrival_stop.name,
              icon: {
                path: google.maps.SymbolPath.CIRCLE,
                scale: 6,
                fillColor: strokeColor,
                fillOpacity: 1,
                strokeColor: '#fff',
                strokeWeight: 2
              }
            });
            this.currentMarkers.push(arrMarker);
          }
        }
      }
    });

    // Add start marker (green)
    if (route.steps.length > 0 && route.steps[0].start_location) {
      const startMarker = new google.maps.Marker({
        position: route.steps[0].start_location,
        map: map,
        title: 'Start',
        icon: {
          path: google.maps.SymbolPath.CIRCLE,
          scale: 10,
          fillColor: '#34A853',
          fillOpacity: 1,
          strokeColor: '#fff',
          strokeWeight: 3
        }
      });
      this.currentMarkers.push(startMarker);
      bounds.extend(route.steps[0].start_location);
    }

    // Add end marker (red)
    const lastStep = route.steps[route.steps.length - 1];
    if (lastStep && lastStep.end_location) {
      const endMarker = new google.maps.Marker({
        position: lastStep.end_location,
        map: map,
        title: 'Destination',
        icon: {
          path: google.maps.SymbolPath.CIRCLE,
          scale: 10,
          fillColor: '#EA4335',
          fillOpacity: 1,
          strokeColor: '#fff',
          strokeWeight: 3
        }
      });
      this.currentMarkers.push(endMarker);
      bounds.extend(lastStep.end_location);
    }

    // Fit map to show entire route
    map.fitBounds(bounds);
    
    console.log('✅ Route displayed on map successfully');
  }
}

export const mapService = new MapService();
export default mapService;
