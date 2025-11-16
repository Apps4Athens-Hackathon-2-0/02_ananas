// =============================================================================
// AI SERVICE - Handles AI Agent Queries
// =============================================================================

import { apiClient, AIQueryRequest, AIQueryResponse } from './api-client';

export type SearchType = 'ai' | 'classic';

class AIService {
  private initialized = false;

  async initialize(): Promise<void> {
    if (this.initialized) {
      return;
    }

    console.log('🤖 Initializing AI Service...');
    const connected = await apiClient.testConnection();
    
    if (connected) {
      this.initialized = true;
      console.log('✅ AI Service initialized (unified backend)');
    } else {
      console.warn('⚠️ AI Service unavailable - will retry on first query');
    }
  }

  /**
   * Process a general AI query
   */
  async query(
    query: string,
    context?: {
      location?: string;
      date?: string;
      additionalContext?: Record<string, any>;
    }
  ): Promise<AIQueryResponse | null> {
    console.log('🤖 Processing AI query:', query);
    console.log('📍 Context:', context);
    
    try {
      const request: AIQueryRequest = {
        query,
        location: context?.location,
        date: context?.date,
        additional_context: context?.additionalContext,
      };

      console.log('📤 Sending AI request:', request);
      const response = await apiClient.queryAI(request);
      
      if (response) {
        console.log('✅ AI response received:', response);
        console.log('📝 Response text:', response.response);
        console.log('🔧 Tool calls:', response.tool_calls);
        return response;
      } else {
        console.error('❌ AI query failed - no response received');
        return null;
      }
    } catch (error) {
      console.error('❌ AI query error:', error);
      if (error instanceof Error) {
        console.error('Error message:', error.message);
        console.error('Error stack:', error.stack);
      }
      return null;
    }
  }

  /**
   * Get weather information
   */
  async getWeather(location: string, date?: string): Promise<AIQueryResponse | null> {
    console.log('🌤️ Getting weather for:', location);
    
    try {
      const response = await apiClient.getWeather(location, date);
      return response;
    } catch (error) {
      console.error('❌ Weather query error:', error);
      return null;
    }
  }

  /**
   * Get traffic information
   */
  async getTraffic(location: string, date?: string): Promise<AIQueryResponse | null> {
    console.log('🚦 Getting traffic for:', location);
    
    try {
      const response = await apiClient.getTraffic(location, date);
      return response;
    } catch (error) {
      console.error('❌ Traffic query error:', error);
      return null;
    }
  }

  /**
   * Get events information
   */
  async getEvents(location: string, date?: string): Promise<AIQueryResponse | null> {
    console.log('🎉 Getting events for:', location);
    
    try {
      const response = await apiClient.getEvents(location, date);
      return response;
    } catch (error) {
      console.error('❌ Events query error:', error);
      return null;
    }
  }

  /**
   * Resolve location name
   */
  async resolveLocation(locationQuery: string): Promise<AIQueryResponse | null> {
    console.log('📍 Resolving location:', locationQuery);
    
    try {
      const response = await apiClient.resolveLocation(locationQuery);
      return response;
    } catch (error) {
      console.error('❌ Location resolution error:', error);
      return null;
    }
  }

  /**
   * Smart search that determines what kind of query it is and routes appropriately
   */
  async smartSearch(
    query: string,
    searchType: SearchType = 'ai',
    context?: {
      location?: string;
      date?: string;
    }
  ): Promise<{
    type: 'weather' | 'traffic' | 'events' | 'location' | 'general';
    response: AIQueryResponse | null;
  }> {
    console.log('🔍 SmartSearch called with:', { query, searchType, context });
    const lowerQuery = query.toLowerCase();

    // Determine query type
    let queryType: 'weather' | 'traffic' | 'events' | 'location' | 'general' = 'general';

    if (
      lowerQuery.includes('weather') ||
      lowerQuery.includes('temperature') ||
      lowerQuery.includes('rain') ||
      lowerQuery.includes('sunny')
    ) {
      queryType = 'weather';
    } else if (
      lowerQuery.includes('traffic') ||
      lowerQuery.includes('λαϊκή') ||
      lowerQuery.includes('laiki') ||
      lowerQuery.includes('closure') ||
      lowerQuery.includes('road')
    ) {
      queryType = 'traffic';
    } else if (
      lowerQuery.includes('event') ||
      lowerQuery.includes('concert') ||
      lowerQuery.includes('festival') ||
      lowerQuery.includes('happening')
    ) {
      queryType = 'events';
    } else if (
      lowerQuery.includes('where is') ||
      lowerQuery.includes('location of') ||
      lowerQuery.includes('find')
    ) {
      queryType = 'location';
    }

    console.log('🔍 Query type detected:', queryType);
    console.log('🔍 Search type:', searchType);

    let response: AIQueryResponse | null = null;

    if (searchType === 'ai') {
      console.log('🤖 Using AI Agent for query processing');
      // Use AI Agent for all queries
      try {
        switch (queryType) {
          case 'weather':
            console.log('🌤️ Routing to weather endpoint');
            response = await this.getWeather(context?.location || '', context?.date);
            break;
          case 'traffic':
            console.log('🚦 Routing to traffic endpoint');
            response = await this.getTraffic(context?.location || '', context?.date);
            break;
          case 'events':
            console.log('🎉 Routing to events endpoint');
            response = await this.getEvents(context?.location || '', context?.date);
            break;
          case 'location':
            console.log('📍 Routing to location resolution endpoint');
            response = await this.resolveLocation(query);
            break;
          default:
            console.log('💬 Routing to general query endpoint');
            response = await this.query(query, context);
        }
        console.log('✅ AI Agent response:', response);
      } catch (error) {
        console.error('❌ Error during AI Agent processing:', error);
        throw error;
      }
    } else {
      // Classic search - just return the query as-is
      response = {
        status: 'success',
        query: query,
        response: `Classic search results for: "${query}"`,
        tool_calls: [],
        timestamp: new Date().toISOString(),
      };
    }

    console.log('📦 SmartSearch returning:', { type: queryType, response });
    return {
      type: queryType,
      response,
    };
  }
}

export const aiService = new AIService();
export default aiService;
