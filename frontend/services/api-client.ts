// =============================================================================
// API CLIENT - Connection to Backend Services
// =============================================================================
// This handles API calls to the FastAPI backend (Google Maps + OASA + AI Agent)

export interface ApiResponse<T = any> {
  success: boolean;
  data?: T;
  error?: string;
  message?: string;
}

export interface Location {
  name: string;
  address: string;
  lat?: number;
  lng?: number;
}

export interface RouteRequest {
  start_location: Location;
  destinations: Location[];
  arrival_time?: string;
  departure_time?: string;
  mode?: string;
}

export interface TransitStep {
  step_number: number;
  instruction: string;
  travel_mode: string;
  duration: number;
  duration_text: string;
  distance: number;
  distance_text: string;
  start_location: { lat: number; lng: number };
  end_location: { lat: number; lng: number };
  transit_details?: any;
  oasa_real_time?: any;
}

export interface RouteResponse {
  optimized_order: string[];
  total_duration: number;
  total_distance: number;
  departure_time: string;
  arrival_time: string;
  overall_eta: string;
  steps: TransitStep[];
  summary: string;
  alternative_routes_checked: number;
  route_description: string;
  uses_real_time_oasa: boolean;
}

export interface AIQueryRequest {
  query: string;
  location?: string;
  date?: string;
  additional_context?: Record<string, any>;
}

export interface AIQueryResponse {
  status: string;
  query: string;
  response: string;
  tool_calls: any[];
  timestamp: string;
  error?: string;
}

class ApiClient {
  private baseUrl: string;

  constructor(baseUrl?: string) {
    // Auto-detect server URL based on current host
    if (!baseUrl) {
      // Check if we're in the browser (client-side)
      if (typeof window !== 'undefined') {
        const currentHost = window.location.hostname;
        if (currentHost === 'localhost' || currentHost === '127.0.0.1') {
          this.baseUrl = 'http://localhost:8000/api';
        } else {
          this.baseUrl = `http://${currentHost}:8000/api`;
        }
      } else {
        // Server-side default - ensure /api suffix
        const envUrl = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000';
        this.baseUrl = envUrl.endsWith('/api') ? envUrl : `${envUrl}/api`;
      }
    } else {
      // Ensure /api suffix
      this.baseUrl = baseUrl.endsWith('/api') ? baseUrl : `${baseUrl}/api`;
    }

    if (typeof window !== 'undefined') {
      console.log(`🔗 API Client initialized - Unified Backend API: ${this.baseUrl}`);
    }
  }

  // Update server URLs
  setServerUrl(url: string) {
    this.baseUrl = url;
    console.log(`🔗 Backend API updated to: ${url}`);
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<ApiResponse<T>> {
    const url = `${this.baseUrl}${endpoint}`;

    try {
      const response = await fetch(url, {
        ...options,
        headers: {
          'Content-Type': 'application/json',
          ...options.headers,
        },
      });

      if (!response.ok) {
        const errorText = await response.text();
        throw new Error(`HTTP ${response.status}: ${errorText}`);
      }

      const data = await response.json();
      return {
        success: true,
        data,
      };
    } catch (error) {
      console.error('❌ API Request failed:', error);
      return {
        success: false,
        error: error instanceof Error ? error.message : 'Unknown error',
      };
    }
  }

  // =============================================================================
  // BACKEND API - ROUTE OPTIMIZATION (Google Maps + OASA)
  // =============================================================================

  async optimizeRoute(request: RouteRequest, alternatives: boolean = false): Promise<RouteResponse | { alternatives: RouteResponse[] } | null> {
    const url = alternatives ? '/optimize-route?alternatives=true' : '/optimize-route';
    const response = await this.request<RouteResponse | { alternatives: RouteResponse[] }>(url, {
      method: 'POST',
      body: JSON.stringify(request),
    });

    if (response.success && response.data) {
      return response.data;
    }
    return null;
  }

  async testOASA(): Promise<any> {
    const response = await this.request<any>('/test-oasa', {
      method: 'GET',
    });

    return response.data || null;
  }

  async getSchedule(lineName: string): Promise<any> {
    const response = await this.request<any>(`/get-schedule/${lineName}`, {
      method: 'GET',
    });

    return response.data || null;
  }

  // =============================================================================
  // AI AGENT API - LOCATION/WEATHER/EVENTS/TRAFFIC QUERIES
  // =============================================================================

  async queryAI(request: AIQueryRequest): Promise<AIQueryResponse | null> {
    const response = await this.request<AIQueryResponse>(
      '/ai/query',
      {
        method: 'POST',
        body: JSON.stringify(request),
      }
    );

    if (response.success && response.data) {
      return response.data;
    }
    return null;
  }

  async getWeather(location: string, date?: string): Promise<AIQueryResponse | null> {
    const response = await this.request<AIQueryResponse>(
      '/ai/weather',
      {
        method: 'POST',
        body: JSON.stringify({ location, date }),
      }
    );

    return response.data || null;
  }

  async getTraffic(location: string, date?: string): Promise<AIQueryResponse | null> {
    const response = await this.request<AIQueryResponse>(
      '/ai/traffic',
      {
        method: 'POST',
        body: JSON.stringify({ location, date }),
      }
    );

    return response.data || null;
  }

  async getEvents(location: string, date?: string): Promise<AIQueryResponse | null> {
    const response = await this.request<AIQueryResponse>(
      '/ai/events',
      {
        method: 'POST',
        body: JSON.stringify({ location, date }),
      }
    );

    return response.data || null;
  }

  async resolveLocation(locationQuery: string): Promise<AIQueryResponse | null> {
    const response = await this.request<AIQueryResponse>(
      '/ai/resolve-location',
      {
        method: 'POST',
        body: JSON.stringify({ location_query: locationQuery }),
      }
    );

    return response.data || null;
  }

  // =============================================================================
  // HEALTH CHECKS
  // =============================================================================

  async testConnection(): Promise<boolean> {
    try {
      // Remove /api suffix and call /health endpoint
      const healthUrl = this.baseUrl.includes('/api') 
        ? this.baseUrl.replace('/api', '/health')
        : `${this.baseUrl}/health`
      const response = await fetch(healthUrl, {
        method: 'GET',
        cache: 'no-store'
      });
      return response.ok;
    } catch (error) {
      console.error('❌ Health check failed:', error);
      return false;
    }
  }

  async initialize(): Promise<boolean> {
    const backendOk = await this.testConnection();

    if (backendOk) {
      console.log('✅ Unified Backend API connected');
      return true;
    } else {
      console.error('❌ Backend API unreachable');
      return false;
    }
  }

  // =============================================================================
  // UTILITY METHODS
  // =============================================================================

  getServerStatus(): {
    backendUrl: string;
  } {
    return {
      backendUrl: this.baseUrl,
    };
  }
}

// Lazy singleton instance - only created when accessed
let _apiClientInstance: ApiClient | null = null;

export function getApiClient(): ApiClient {
  if (!_apiClientInstance) {
    _apiClientInstance = new ApiClient();
  }
  return _apiClientInstance;
}

// Export singleton instance - lazy loaded
export const apiClient = new Proxy({} as ApiClient, {
  get(target, prop) {
    const instance = getApiClient();
    const value = (instance as any)[prop];
    return typeof value === 'function' ? value.bind(instance) : value;
  }
});

// Export for direct use
export default apiClient;

// Export the class for custom instances
export { ApiClient };
