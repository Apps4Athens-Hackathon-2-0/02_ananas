// =============================================================================
// SERVER CONFIGURATION
// =============================================================================
// Central configuration for all backend services

export const SERVER_CONFIG = {
  // Unified Backend API (Google Maps + OASA + AI Agent)
  backend: {
    development: 'http://localhost:8000/api',
    production: process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000/api',
  },
  
  // Get environment
  isDevelopment: process.env.NODE_ENV === 'development',
  
  // Auto-detect URLs based on hostname
  getBackendUrl: () => {
    if (typeof window === 'undefined') {
      return SERVER_CONFIG.backend.development;
    }
    
    const hostname = window.location.hostname;
    
    if (hostname === 'localhost' || hostname === '127.0.0.1') {
      return SERVER_CONFIG.backend.development;
    }
    
    return `http://${hostname}:8000/api`;
  },
};

export default SERVER_CONFIG;
