'use client'

import React, { useState, useEffect, useRef } from 'react'
import { GoogleMap, useJsApiLoader, Marker } from '@react-google-maps/api'
import { MapPin } from 'lucide-react'
import { mapService } from '@/services/map-service'

const containerStyle = {
  width: '100%',
  height: '100%'
}

const defaultCenter = {
  lat: 37.9838,
  lng: 23.7275  // Athens center
}

const options = {
  disableDefaultUI: false,
  zoomControl: false,
  streetViewControl: false,
  mapTypeControl: false,
  fullscreenControl: false,
}

interface GoogleMapComponentProps {
  onMapLoad?: (map: google.maps.Map) => void;
  route?: any;
}

export default function GoogleMapComponent({ onMapLoad, route }: GoogleMapComponentProps) {
  const [isMounted, setIsMounted] = useState(false)
  const [center, setCenter] = useState(defaultCenter)
  const [hasGPS, setHasGPS] = useState(false)
  const [isRefreshing, setIsRefreshing] = useState(false)
  const [gpsError, setGpsError] = useState<string | null>(null)
  const [showGPSPrompt, setShowGPSPrompt] = useState(false)
  const mapRef = useRef<google.maps.Map | null>(null)
  const polylineRef = useRef<google.maps.Polyline | null>(null)
  const markersRef = useRef<google.maps.Marker[]>([])
  
  const { isLoaded, loadError } = useJsApiLoader({
    id: 'google-map-script',
    googleMapsApiKey: process.env.NEXT_PUBLIC_GOOGLE_MAPS_API_KEY || '',
  })

  const zoomToLocation = () => {
    setIsRefreshing(true)
    setGpsError(null)
    
    if (!navigator.geolocation) {
      setGpsError('Geolocation not supported')
      setIsRefreshing(false)
      return
    }

    navigator.geolocation.getCurrentPosition(
      (position) => {
        const { latitude, longitude } = position.coords
        const newCenter = { lat: latitude, lng: longitude }
        setCenter(newCenter)
        setHasGPS(true)
        setIsRefreshing(false)
        setGpsError(null)
        
        // Auto zoom to street level
        if (mapRef.current) {
          mapRef.current.panTo(newCenter)
          mapRef.current.setZoom(17)
        }
      },
      (error) => {
        console.log('GPS error:', error.message, error.code)
        setHasGPS(false)
        setIsRefreshing(false)
        
        switch(error.code) {
          case error.PERMISSION_DENIED:
            setShowGPSPrompt(true)
            break
          case error.POSITION_UNAVAILABLE:
            setGpsError('Location unavailable. Try again.')
            break
          case error.TIMEOUT:
            setGpsError('Location request timed out.')
            break
          default:
            setGpsError('Error getting location.')
        }
      },
      {
        enableHighAccuracy: true,
        timeout: 10000,
        maximumAge: 0
      }
    )
  }

  useEffect(() => {
    setIsMounted(true)
    zoomToLocation()
  }, [])

  // Notify parent when map loads and display route when provided
  useEffect(() => {
    if (mapRef.current && onMapLoad) {
      onMapLoad(mapRef.current)
    }
  }, [mapRef.current, onMapLoad])

  // Display route when route prop changes
  useEffect(() => {
    if (mapRef.current && route && route.steps && route.steps.length > 0) {
      // Clear previous route
      if (polylineRef.current) {
        polylineRef.current.setMap(null)
      }
      markersRef.current.forEach(marker => marker.setMap(null))
      markersRef.current = []

      // Display new route
      mapService.displayRouteOnMap(mapRef.current, route)
    }
  }, [route])

  if (loadError) {
    return <div className="w-full h-full bg-red-100 rounded flex items-center justify-center text-red-600">Error loading map</div>
  }

  if (!isMounted || !isLoaded) {
    return <div className="w-full h-full bg-gray-200 rounded flex items-center justify-center">Loading map...</div>
  }

  return (
    <div className="relative w-full h-full">
      <GoogleMap
        mapContainerStyle={containerStyle}
        center={center}
        zoom={15}
        options={options}
        onLoad={(map) => { 
          mapRef.current = map
          if (onMapLoad) {
            onMapLoad(map)
          }
        }}
      >
        <Marker position={center} title={hasGPS ? "Your Location" : "Default Location"} />
      </GoogleMap>
      {gpsError && (
        <div className="fixed top-4 left-4 right-4 bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded z-50">
          {gpsError}
        </div>
      )}
      {showGPSPrompt && (
        <div className="fixed inset-0 bg-black/30 flex items-center justify-center z-50">
          <div className="bg-white rounded-2xl shadow-xl p-6 max-w-sm mx-4">
            <h2 className="text-xl font-semibold text-gray-800 mb-2">Enable Location</h2>
            <p className="text-gray-600 mb-6">This app needs access to your location to show your GPS pin on the map.</p>
            <div className="bg-blue-50 border border-blue-200 rounded p-3 mb-6 text-sm text-gray-700">
              <p className="font-medium mb-2">To enable:</p>
              <ul className="list-disc list-inside space-y-1">
                <li>Turn on location services on your phone</li>
                <li>Grant location permission to your browser</li>
                <li>Tap the refresh button to try again</li>
              </ul>
            </div>
            <button
              onClick={() => setShowGPSPrompt(false)}
              className="w-full bg-blue-600 hover:bg-blue-700 text-white font-medium py-2 px-4 rounded-lg transition"
            >
              Got it
            </button>
          </div>
        </div>
      )}
      <button
        onClick={zoomToLocation}
        disabled={isRefreshing}
        className="fixed top-20 left-4 z-40 bg-blue-600 hover:bg-blue-700 disabled:bg-gray-400 text-white rounded-full p-3 shadow-xl transition-all duration-200 hover:scale-110 disabled:hover:scale-100 active:scale-95"
        title="Επανεστίαση στην τοποθεσία μου"
        aria-label="Zoom to my location"
      >
        <MapPin size={20} className={isRefreshing ? 'animate-pulse' : ''} />
      </button>
    </div>
  )
}