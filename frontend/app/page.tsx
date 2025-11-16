'use client'

import Image from "next/image";
import { ArrowUpIcon } from "lucide-react"
import { Button } from "@/components/ui/button"
import Link from "next/link";
import GoogleMapComponent from "@/components/GoogleMap"
import SearchBar from "@/components/SearchBar"
import LogoAnimation from "@/components/LogoAnimation"
import { useEffect, useState } from "react";
import { apiClient } from "@/services/api-client";

export default function Home() {
  const [isConnected, setIsConnected] = useState(false)
  const [route, setRoute] = useState<any>(null)
  const [aiResponse, setAiResponse] = useState<any>(null)
  const [showLoading, setShowLoading] = useState(true)
  const [mapInstance, setMapInstance] = useState<google.maps.Map | null>(null)

  useEffect(() => {
    // Initialize and test connection on mount
    const initServices = async () => {
      const connected = await apiClient.initialize()
      setIsConnected(connected)
      
      if (connected) {
        console.log('✅ Services connected successfully')
      } else {
        console.warn('⚠️ Some services are unavailable')
      }
    }
    
    initServices()
  }, [])

  const handleMapLoad = (map: google.maps.Map) => {
    console.log('Map loaded in page.tsx')
    setMapInstance(map)
  }

  const handleSearch = (query: string) => {
    console.log('Search query:', query)
  }

  const handleRouteUpdate = (newRoute: any) => {
    console.log('Route updated:', newRoute)
    setRoute(newRoute)
    // You can update the map with this route data
  }

  const handleAIResponse = (response: any) => {
    console.log('AI response:', response)
    setAiResponse(response)
    // You can display this in the UI or update the map
  }

  const handleLoadingComplete = () => {
    setShowLoading(false)
  }

  return (
    <div className="relative w-screen h-screen overflow-hidden">
      {/* Logo Animation on first load */}
      {showLoading && (
        <LogoAnimation 
          onComplete={handleLoadingComplete}
          duration={2500}
        />
      )}
      {/* Connection status indicator - COMMENTED OUT FOR DEBUGGING */}
      {/* <div className="absolute top-4 right-4 z-10 bg-white/90 backdrop-blur-sm rounded-full px-4 py-2 shadow-lg">
        <div className="flex items-center gap-2">
          <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-500' : 'bg-red-500'}`} />
          <span className="text-xs font-medium">
            {isConnected ? 'Connected' : 'Offline'}
          </span>
        </div>
      </div> */}

      <GoogleMapComponent onMapLoad={handleMapLoad} route={route} />
      <SearchBar 
        onSubmit={handleSearch} 
        onRouteUpdate={handleRouteUpdate}
        onAIResponse={handleAIResponse}
        mapInstance={mapInstance}
      />

      {/* Route Instructions Panel with OASA Details */}
      {route && route.steps && route.steps.length > 0 && (
        <div className="fixed top-20 right-4 z-30 bg-white/95 backdrop-blur-lg rounded-2xl shadow-2xl border border-gray-200 overflow-hidden w-96 max-h-[70vh] flex flex-col">
          {/* Header */}
          <div className="p-4 border-b border-gray-200 bg-gradient-to-r from-blue-600 to-blue-500">
            <h3 className="text-lg font-bold text-white">Route Instructions</h3>
            <div className="flex items-center gap-4 mt-2 text-white/90 text-sm">
              <span>🕐 {route.total_duration} min</span>
              <span>📍 {route.total_distance.toFixed(1)} km</span>
            </div>
          </div>

          {/* Instructions List */}
          <div className="flex-1 overflow-y-auto p-4 space-y-3">
            {route.steps.map((step: any, index: number) => {
              const getModeIcon = (mode: string) => {
                switch(mode.toUpperCase()) {
                  case 'WALKING': return '🚶'
                  case 'TRANSIT': return '🚌'
                  case 'DRIVING': return '🚗'
                  case 'BICYCLING': return '🚴'
                  default: return '🚌'
                }
              }

              const getVehicleIcon = (vehicleType: string) => {
                switch(vehicleType?.toUpperCase()) {
                  case 'BUS': return '🚌'
                  case 'SUBWAY':
                  case 'METRO_RAIL': return '🚇'
                  case 'TRAM': return '🚊'
                  case 'RAIL':
                  case 'HEAVY_RAIL': return '🚆'
                  default: return '🚌'
                }
              }

              return (
                <div key={index} className="bg-gray-50 rounded-lg p-3 border border-gray-200">
                  {/* Step Number and Mode */}
                  <div className="flex items-start gap-3">
                    <div className="flex-shrink-0">
                      <div className="w-8 h-8 bg-blue-100 text-blue-700 rounded-full flex items-center justify-center font-bold text-sm">
                        {index + 1}
                      </div>
                    </div>
                    
                    <div className="flex-1 min-w-0">
                      {/* Walking Step */}
                      {step.travel_mode === 'WALKING' && (
                        <div>
                          <div className="flex items-center gap-2 mb-1">
                            <span className="text-xl">{getModeIcon(step.travel_mode)}</span>
                            <span className="font-semibold text-gray-900">Walk</span>
                          </div>
                          <p className="text-sm text-gray-700" dangerouslySetInnerHTML={{ __html: step.instruction }} />
                          <div className="flex items-center gap-3 mt-2 text-xs text-gray-600">
                            <span>⏱️ {step.duration_text}</span>
                            <span>📏 {step.distance_text}</span>
                          </div>
                        </div>
                      )}

                      {/* Transit Step with OASA Data */}
                      {step.travel_mode === 'TRANSIT' && step.transit_details && (
                        <div>
                          <div className="flex items-center gap-2 mb-2">
                            <span className="text-xl">
                              {getVehicleIcon(step.transit_details.line?.vehicle?.type)}
                            </span>
                            <span className="font-semibold text-gray-900">
                              {step.transit_details.line?.vehicle?.type === 'BUS' ? 'Bus' : 
                               step.transit_details.line?.vehicle?.type === 'SUBWAY' || step.transit_details.line?.vehicle?.type === 'METRO_RAIL' ? 'Metro' :
                               step.transit_details.line?.vehicle?.type === 'TRAM' ? 'Tram' : 'Transit'}
                            </span>
                            <span 
                              className="font-bold px-2 py-0.5 rounded text-white text-sm"
                              style={{ 
                                backgroundColor: step.transit_details.line?.color ? `#${step.transit_details.line.color}` : '#4285F4' 
                              }}
                            >
                              {step.transit_details.line?.short_name || step.transit_details.line?.name}
                            </span>
                          </div>

                          {/* Departure */}
                          <div className="mb-2">
                            <div className="flex items-start gap-2">
                              <span className="text-green-600 font-bold text-xs mt-0.5">FROM</span>
                              <div className="flex-1">
                                <p className="text-sm font-medium text-gray-900">
                                  {step.transit_details.departure_stop?.name}
                                </p>
                                {step.transit_details.departure_time && (
                                  <p className="text-xs text-gray-600">
                                    🕐 {step.transit_details.departure_time.text}
                                  </p>
                                )}
                              </div>
                            </div>
                          </div>

                          {/* OASA Real-time Info */}
                          {step.oasa_real_time && (
                            <div className="bg-green-50 border border-green-200 rounded p-2 mb-2">
                              <p className="text-xs font-semibold text-green-700 mb-1">
                                ✅ Real-time OASA Data
                              </p>
                              {step.oasa_real_time.next_arrival_minutes !== undefined && (
                                <p className="text-xs text-gray-700">
                                  Next bus in: <span className="font-bold">{step.oasa_real_time.next_arrival_minutes} min</span>
                                </p>
                              )}
                              {step.oasa_real_time.line_descr && (
                                <p className="text-xs text-gray-600 mt-1">
                                  {step.oasa_real_time.line_descr}
                                </p>
                              )}
                            </div>
                          )}

                          {/* Arrival */}
                          <div className="mb-2">
                            <div className="flex items-start gap-2">
                              <span className="text-red-600 font-bold text-xs mt-0.5">TO</span>
                              <div className="flex-1">
                                <p className="text-sm font-medium text-gray-900">
                                  {step.transit_details.arrival_stop?.name}
                                </p>
                                {step.transit_details.arrival_time && (
                                  <p className="text-xs text-gray-600">
                                    🕐 {step.transit_details.arrival_time.text}
                                  </p>
                                )}
                              </div>
                            </div>
                          </div>

                          {/* Duration & Stops */}
                          <div className="flex items-center gap-3 mt-2 text-xs text-gray-600">
                            <span>⏱️ {step.duration_text}</span>
                            {step.transit_details.num_stops && (
                              <span>🛑 {step.transit_details.num_stops} stops</span>
                            )}
                          </div>
                        </div>
                      )}

                      {/* Driving/Bicycling Step */}
                      {(step.travel_mode === 'DRIVING' || step.travel_mode === 'BICYCLING') && (
                        <div>
                          <div className="flex items-center gap-2 mb-1">
                            <span className="text-xl">{getModeIcon(step.travel_mode)}</span>
                            <span className="font-semibold text-gray-900">
                              {step.travel_mode === 'DRIVING' ? 'Drive' : 'Bike'}
                            </span>
                          </div>
                          <p className="text-sm text-gray-700" dangerouslySetInnerHTML={{ __html: step.instruction }} />
                          <div className="flex items-center gap-3 mt-2 text-xs text-gray-600">
                            <span>⏱️ {step.duration_text}</span>
                            <span>📏 {step.distance_text}</span>
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                </div>
              )
            })}
          </div>

          {/* Footer with ETA */}
          <div className="p-3 border-t border-gray-200 bg-gray-50 text-center">
            <p className="text-sm text-gray-700">
              Estimated arrival: <span className="font-bold text-gray-900">
                {new Date(route.arrival_time).toLocaleTimeString('el-GR', { 
                  hour: '2-digit', 
                  minute: '2-digit' 
                })}
              </span>
            </p>
          </div>
        </div>
      )}
    </div>
  );
}