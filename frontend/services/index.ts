// =============================================================================
// SERVICES INDEX - Export all services
// =============================================================================

export { apiClient } from './api-client';
export { mapService } from './map-service';
export { aiService } from './ai-service';

export type { 
  ApiResponse,
  Location,
  RouteRequest,
  RouteResponse,
  TransitStep,
  AIQueryRequest,
  AIQueryResponse,
} from './api-client';

export type { SearchType } from './ai-service';
