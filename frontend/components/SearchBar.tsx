'use client'

import React, { useState, useRef, useCallback, useEffect } from 'react'
import { Search, Mic, Send, X, Zap, Ban, MapPin, Navigation, Car, Footprints, Bus, Bike } from 'lucide-react'
import { Button } from '@/components/ui/button'
import { aiService, SearchType } from '@/services/ai-service'
import { mapService } from '@/services/map-service'

interface SearchBarProps {
  onSubmit?: (query: string) => void
  onRouteUpdate?: (route: any) => void
  onAIResponse?: (response: any) => void
  mapInstance?: google.maps.Map | null
}

interface PlaceSuggestion {
  place_id: string
  description: string
  main_text: string
  secondary_text: string
  type: 'current_location' | 'place'
}

const rgbAnimationStyles = `
  @keyframes rgbPulse {
    0% {
      box-shadow: 0 0 0 0 rgba(255, 0, 0, 0.7),
                  0 0 0 0 rgba(0, 255, 0, 0),
                  0 0 0 0 rgba(0, 0, 255, 0);
    }
    33% {
      box-shadow: 0 0 0 4px rgba(255, 0, 0, 0),
                  0 0 0 8px rgba(0, 255, 0, 0.7),
                  0 0 0 12px rgba(0, 0, 255, 0);
    }
    66% {
      box-shadow: 0 0 0 4px rgba(255, 0, 0, 0),
                  0 0 0 8px rgba(0, 255, 0, 0),
                  0 0 0 12px rgba(0, 0, 255, 0.7);
    }
    100% {
      box-shadow: 0 0 0 0 rgba(255, 0, 0, 0),
                  0 0 0 0 rgba(0, 255, 0, 0),
                  0 0 0 0 rgba(0, 0, 255, 0);
    }
  }

  .rgb-pulse {
    animation: rgbPulse 1.5s ease-out;
  }

  .search-btn:hover {
    animation: rgbPulse 1.5s ease-out infinite;
  }
`


export default function SearchBar({ onSubmit, onRouteUpdate, onAIResponse, mapInstance }: SearchBarProps) {
  const [isOpen, setIsOpen] = useState(false)
  const [query, setQuery] = useState('')
  const [fromLocation, setFromLocation] = useState('')
  const [toLocation, setToLocation] = useState('')
  const [fromSuggestions, setFromSuggestions] = useState<PlaceSuggestion[]>([])
  const [toSuggestions, setToSuggestions] = useState<PlaceSuggestion[]>([])
  const [showFromSuggestions, setShowFromSuggestions] = useState(false)
  const [showToSuggestions, setShowToSuggestions] = useState(false)
  const [activeField, setActiveField] = useState<'from' | 'to' | null>(null)
  const [isListening, setIsListening] = useState(false)
  const [response, setResponse] = useState('')
  const [showSearchMenu, setShowSearchMenu] = useState(false)
  const [searchType, setSearchType] = useState<'ai' | 'classic' | null>(null)
  const [selectedIndex, setSelectedIndex] = useState(0)
  const [isProcessing, setIsProcessing] = useState(false)
  const [toastMessage, setToastMessage] = useState('')
  const [showToast, setShowToast] = useState(false)
  const [travelMode, setTravelMode] = useState<'driving' | 'walking' | 'transit' | 'bicycling'>('transit')
  // const [showAlternatives, setShowAlternatives] = useState(false)
  // const [routeAlternatives, setRouteAlternatives] = useState<any[]>([])
  // const [selectedRouteIndex, setSelectedRouteIndex] = useState(0)

  const fromInputRef = useRef<HTMLInputElement>(null)
  const toInputRef = useRef<HTMLInputElement>(null)
  const fromSuggestionsRef = useRef<HTMLDivElement>(null)
  const toSuggestionsRef = useRef<HTMLDivElement>(null)
  const debounceTimerFrom = useRef<NodeJS.Timeout | null>(null)
  const debounceTimerTo = useRef<NodeJS.Timeout | null>(null)

  const pointerIdRef = useRef<number | null>(null)
  const startXRef = useRef(0)
  const startYRef = useRef(0)
  const hasSwipedRef = useRef(false)
  const isHoldingRef = useRef(false)

  const SWIPE_THRESHOLD = 50
  const HOLD_DURATION = 150

  const searchOptions = [
    { id: 'ai', label: 'AI Search', icon: Zap, color: 'text-blue-600' },
    { id: 'classic', label: 'Classic Search', icon: Search, color: 'text-gray-600' },
    { id: 'cancel', label: 'Cancel', icon: Ban, color: 'text-red-500' }
  ]

  const handleSelectType = useCallback((type: 'ai' | 'classic' | 'cancel') => {
    setShowSearchMenu(false)

    if (type === 'cancel') {
      setIsOpen(false)
      setSearchType(null)
      setQuery('')
      setFromLocation('')
      setToLocation('')
      setResponse('')
    } else {
      setSearchType(type)
      setIsOpen(true)
      
      // Auto-fill "From" with "Your Location" for classic search
      if (type === 'classic') {
        setFromLocation('Your Location')
      }
    }
  }, [])

  // Show toast notification
  const showToastNotification = (message: string, duration: number = 5000) => {
    setToastMessage(message)
    setShowToast(true)
    setTimeout(() => {
      setShowToast(false)
    }, duration)
  }

  // Fetch autocomplete suggestions
  const fetchSuggestions = async (query: string, field: 'from' | 'to') => {
    if (!query.trim() || query === 'Your Location') {
      if (field === 'from') {
        setFromSuggestions([])
      } else {
        setToSuggestions([])
      }
      return
    }

    try {
      const backendUrl = process.env.NEXT_PUBLIC_BACKEND_URL || 'http://localhost:8000'
      const response = await fetch(
        `${backendUrl}/api/autocomplete?input=${encodeURIComponent(query)}`
      )
      
      if (response.ok) {
        const data = await response.json()
        const placeSuggestions: PlaceSuggestion[] = data.predictions.map((p: any) => ({
          place_id: p.place_id,
          description: p.description,
          main_text: p.structured_formatting.main_text,
          secondary_text: p.structured_formatting.secondary_text || '',
          type: 'place' as const
        }))
        
        // Add "Your Location" as first option for "From" field
        let allSuggestions: PlaceSuggestion[] = placeSuggestions
        if (field === 'from') {
          allSuggestions = [
            {
              place_id: 'current_location',
              description: 'Your Location',
              main_text: 'Your Location',
              secondary_text: 'Use current GPS position',
              type: 'current_location'
            },
            ...placeSuggestions
          ]
        }
        
        if (field === 'from') {
          setFromSuggestions(allSuggestions)
        } else {
          setToSuggestions(allSuggestions)
        }
      }
    } catch (error) {
      console.error('Error fetching suggestions:', error)
    }
  }

  // Handle input change with debouncing
  const handleFromInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value
    setFromLocation(value)
    setShowFromSuggestions(true)
    setActiveField('from')

    if (debounceTimerFrom.current) {
      clearTimeout(debounceTimerFrom.current)
    }

    debounceTimerFrom.current = setTimeout(() => {
      fetchSuggestions(value, 'from')
    }, 300)
  }

  const handleToInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value
    setToLocation(value)
    setShowToSuggestions(true)
    setActiveField('to')

    if (debounceTimerTo.current) {
      clearTimeout(debounceTimerTo.current)
    }

    debounceTimerTo.current = setTimeout(() => {
      fetchSuggestions(value, 'to')
    }, 300)
  }

  // Handle suggestion selection
  const handleSelectSuggestion = (suggestion: PlaceSuggestion, field: 'from' | 'to') => {
    if (field === 'from') {
      setFromLocation(suggestion.main_text)
      setShowFromSuggestions(false)
      setFromSuggestions([])
      // Focus on "To" field after selecting "From"
      setTimeout(() => toInputRef.current?.focus(), 100)
    } else {
      setToLocation(suggestion.main_text)
      setShowToSuggestions(false)
      setToSuggestions([])
    }
  }

  const handleButtonPointerDown = (e: React.PointerEvent) => {
    e.preventDefault()
    if (e.button && e.button !== 0) return
    
    isHoldingRef.current = true
    setTimeout(() => {
      if (isHoldingRef.current) {
        setShowSearchMenu(true)
      }
    }, HOLD_DURATION)
    
    const target = e.currentTarget as Element
    try {
      target.setPointerCapture(e.pointerId)
    } catch (err) {}
    pointerIdRef.current = e.pointerId
    startXRef.current = e.clientX
    startYRef.current = e.clientY
    hasSwipedRef.current = false
  }

  const handleButtonPointerUp = (e: React.PointerEvent) => {
    const target = e.currentTarget as Element
    try {
      if (pointerIdRef.current != null) target.releasePointerCapture(pointerIdRef.current)
    } catch (err) {}
    
    isHoldingRef.current = false
    
    if (showSearchMenu) {
      const selectedOption = searchOptions[selectedIndex].id as 'ai' | 'classic' | 'cancel'
      handleSelectType(selectedOption)
    }

    pointerIdRef.current = null
    hasSwipedRef.current = false
    startXRef.current = 0
    startYRef.current = 0
  }

  const handleMenuPointerMove = (e: React.PointerEvent) => {
    if (pointerIdRef.current !== e.pointerId || !showSearchMenu) return
    const dx = e.clientX - startXRef.current
    const dy = e.clientY - startYRef.current

    if (Math.abs(dx) > Math.abs(dy) && Math.abs(dx) > SWIPE_THRESHOLD) {
      hasSwipedRef.current = true
      
      let nextIndex = selectedIndex
      if (dx > 0) {
        nextIndex = (selectedIndex + 1) % searchOptions.length
      } else {
        nextIndex = (selectedIndex - 1 + searchOptions.length) % searchOptions.length
      }
      setSelectedIndex(nextIndex)
      startXRef.current = e.clientX
      startYRef.current = e.clientY
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (searchType === 'classic') {
      if (!toLocation.trim() || isProcessing) return
      
      setIsProcessing(true)
      setResponse('🔄 Finding route with real-time OASA data...')
      showToastNotification('🔄 Finding route with real-time OASA data...')
      
      try {
        // Get "from" location
        let startLocation
        if (fromLocation === 'Your Location' || !fromLocation.trim()) {
          startLocation = await mapService.getCurrentLocation()
          if (!startLocation) {
            showToastNotification('❌ Could not get your current location. Please enable GPS.')
            setIsProcessing(false)
            return
          }
        } else {
          startLocation = await mapService.geocodeAddress(fromLocation)
          if (!startLocation) {
            // Try AI-powered location correction
            showToastNotification(`🤖 Location not found. Asking AI for help...`)
            try {
              const aiResponse = await aiService.query(
                `What is the correct full address or location name for "${fromLocation}" in Athens, Greece? Provide only the corrected location name, nothing else.`
              )
              
              if (aiResponse && aiResponse.response) {
                const correctedLocation = aiResponse.response.trim()
                showToastNotification(`🤖 AI suggests: "${correctedLocation}". Trying again...`)
                
                // Try with corrected location
                startLocation = await mapService.geocodeAddress(correctedLocation)
                if (startLocation) {
                  setFromLocation(correctedLocation)
                } else {
                  showToastNotification(`❌ Could not find location even with AI help: "${fromLocation}"`)
                  setIsProcessing(false)
                  return
                }
              } else {
                showToastNotification(`❌ Could not find location: "${fromLocation}"`)
                setIsProcessing(false)
                return
              }
            } catch (error) {
              showToastNotification(`❌ Could not find location: "${fromLocation}"`)
              setIsProcessing(false)
              return
            }
          }
        }
        
        // Get "to" location
        let destination = await mapService.geocodeAddress(toLocation)
        if (!destination) {
          // Try AI-powered location correction
          showToastNotification(`🤖 Destination not found. Asking AI for help...`)
          try {
            const aiResponse = await aiService.query(
              `What is the correct full address or location name for "${toLocation}" in Athens, Greece? Provide only the corrected location name, nothing else.`
            )
            
            if (aiResponse && aiResponse.response) {
              const correctedLocation = aiResponse.response.trim()
              showToastNotification(`🤖 AI suggests: "${correctedLocation}". Trying again...`)
              
              // Try with corrected location
              destination = await mapService.geocodeAddress(correctedLocation)
              if (destination) {
                setToLocation(correctedLocation)
              } else {
                showToastNotification(`❌ Could not find location even with AI help: "${toLocation}"`)
                setIsProcessing(false)
                return
              }
            } else {
              showToastNotification(`❌ Could not find location: "${toLocation}"`)
              setIsProcessing(false)
              return
            }
          } catch (error) {
            showToastNotification(`❌ Could not find location: "${toLocation}"`)
            setIsProcessing(false)
            return
          }
        }
        
        onSubmit?.(`From ${fromLocation} to ${toLocation}`)
        
        // Get optimized route (BEST route only)
        const result = await mapService.optimizeRoute(
          startLocation,
          [destination],
          {
            departureTime: new Date(),
            mode: travelMode,
            alternatives: false  // Only get best route
          }
        )
        
        if (result && 'steps' in result) {
          // Best route returned
          const route = result as any
          
          onRouteUpdate?.(route)
          
          // Display route on map
          if (mapInstance && route.steps && route.steps.length > 0) {
            mapService.displayRouteOnMap(mapInstance, route)
          }
          
          showToastNotification(`✅ Route found! ${route.total_duration} min, ${route.total_distance.toFixed(1)} km`, 5000)
        } else {
          showToastNotification('❌ No routes found. Try different locations.')
        }
        
      } catch (error) {
        console.error('Error getting route:', error)
        showToastNotification(`❌ Error: ${error instanceof Error ? error.message : 'Could not get route.'}`)
      } finally {
        setIsProcessing(false)
      }
    } else if (searchType === 'ai') {
      if (!query.trim() || isProcessing) return
      
      setIsProcessing(true)
      setResponse('🔄 Processing your request...')
      console.log('🤖 [SearchBar] Starting AI search for:', query)
      
      try {
        onSubmit?.(query)
        
        console.log('🤖 [SearchBar] Calling aiService.smartSearch...')
        const result = await aiService.smartSearch(query, 'ai')
        console.log('🤖 [SearchBar] smartSearch result:', result)
        
        if (result.response) {
          const aiResponse = result.response
          console.log('🤖 [SearchBar] AI Response received:', aiResponse)
          console.log('📝 Response text:', aiResponse.response)
          console.log('🔧 Tool calls:', aiResponse.tool_calls)
          
          setResponse(aiResponse.response)
          onAIResponse?.(aiResponse)
          
          // Check if the response contains route information
          if (aiResponse.tool_calls && aiResponse.tool_calls.length > 0) {
            console.log('🔍 [SearchBar] Checking tool calls for route...')
            const routeTool = aiResponse.tool_calls.find(
              (tool: any) => tool.tool === 'multi_destination_route'
            )
            
            if (routeTool && routeTool.result) {
              console.log('🗺️ [SearchBar] Route found in tool calls:', routeTool.result)
              // AI returned a route - display it
              const route = routeTool.result
              if (route && route.steps && mapInstance) {
                console.log('🗺️ [SearchBar] Displaying route on map')
                mapService.displayRouteOnMap(mapInstance, route)
                onRouteUpdate?.(route)
                showToastNotification(
                  `✅ ${aiResponse.response}\n\nRoute: ${route.total_duration} min, ${route.total_distance?.toFixed(1)} km`,
                  6000
                )
              } else {
                console.log('✅ [SearchBar] Route received but no steps or no map instance')
                showToastNotification(`✅ ${aiResponse.response}`, 5000)
              }
            } else {
              console.log('✅ [SearchBar] No route in tool calls')
              showToastNotification(`✅ ${aiResponse.response}`, 5000)
            }
          } else {
            console.log('✅ [SearchBar] No tool calls in response')
            showToastNotification(`✅ ${aiResponse.response}`, 5000)
          }
          
          // Auto-close modal after short delay
          setTimeout(() => {
            console.log('🔄 [SearchBar] Auto-closing modal')
            setQuery('')
            setIsOpen(false)
            setResponse('')
          }, 3000)
        } else {
          console.error('❌ [SearchBar] No response in result')
          const errorMsg = 'Failed to get AI response. Please try again.'
          setResponse(`❌ ${errorMsg}`)
          showToastNotification(`❌ ${errorMsg}`)
        }
      } catch (error) {
        console.error('❌ [SearchBar] Search error:', error)
        if (error instanceof Error) {
          console.error('Error name:', error.name)
          console.error('Error message:', error.message)
          console.error('Error stack:', error.stack)
        }
        const errorMsg = error instanceof Error ? error.message : 'An error occurred'
        setResponse(`❌ Error: ${errorMsg}`)
        showToastNotification(`❌ Error: ${errorMsg}`)
      } finally {
        setIsProcessing(false)
        console.log('✅ [SearchBar] AI search completed, isProcessing set to false')
      }
    }
  }

  const handleVoiceSearch = () => {
    if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
      alert('Speech recognition not supported in your browser')
      return
    }

    const SpeechRecognition =
      (window as any).webkitSpeechRecognition ||
      (window as any).SpeechRecognition

    const recognition = new SpeechRecognition()
    recognition.onstart = () => setIsListening(true)
    recognition.onresult = (event: any) => {
      const transcript = Array.from(event.results)
        .map((r: any) => r[0].transcript)
        .join('')
      setQuery(transcript)
    }
    recognition.onend = () => {
      setIsListening(false)
      try {
        recognition.stop()
      } catch (err) {}
    }
    recognition.start()
  }

  // Click outside to close suggestions
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (
        fromSuggestionsRef.current &&
        !fromSuggestionsRef.current.contains(event.target as Node) &&
        fromInputRef.current &&
        !fromInputRef.current.contains(event.target as Node)
      ) {
        setShowFromSuggestions(false)
      }
      
      if (
        toSuggestionsRef.current &&
        !toSuggestionsRef.current.contains(event.target as Node) &&
        toInputRef.current &&
        !toInputRef.current.contains(event.target as Node)
      ) {
        setShowToSuggestions(false)
      }
    }

    document.addEventListener('mousedown', handleClickOutside)
    return () => document.removeEventListener('mousedown', handleClickOutside)
  }, [])

  return (
    <>
      <style>{rgbAnimationStyles}</style>

      {/* Floating Search Button with Hold & Swipe */}
      <button
        onPointerDown={handleButtonPointerDown}
        onPointerUp={handleButtonPointerUp}
        onPointerMove={handleMenuPointerMove}
        className={`search-btn fixed bottom-8 left-1/2 transform -translate-x-1/2 z-20 bg-white text-blue-600 rounded-full p-4 shadow-lg transition-all duration-300 ${
          showSearchMenu ? 'ring-4 ring-blue-500 scale-110' : 'hover:bg-gray-50'
        }`}
        title="Hold to select search type"
        style={{ touchAction: 'none' }}
      >
        <Search size={24} />
      </button>

      {/* Search Menu */}
      {showSearchMenu && (
        <div className="fixed bottom-24 left-1/2 transform -translate-x-1/2 z-30 flex flex-col items-center gap-4 animate-in fade-in-0 slide-in-from-bottom-2 duration-300">
          <div className="flex items-center gap-6">
            {searchOptions.map((option, index) => {
              const IconComponent = option.icon
              const isSelected = index === selectedIndex
              return (
                <div
                  key={option.id}
                  className={`w-16 h-16 rounded-full bg-white shadow-xl transition-all transform flex items-center justify-center border-2 flex-shrink-0 ${
                    isSelected ? 'scale-125 border-blue-500 ring-4 ring-blue-300' : 'border-gray-200'
                  }`}
                  title={option.label}
                  onClick={() => handleSelectType(option.id as 'ai' | 'classic' | 'cancel')}
                >
                  <IconComponent size={28} className={option.color} />
                </div>
              )
            })}
          </div>
          <p className="text-xs text-white bg-black/50 rounded-full px-3 py-1 text-center mt-2">
            Swipe left or right to select • Release to confirm
          </p>
        </div>
      )}

      {/* Overlay */}
      {isOpen && (
        <div
          className="fixed inset-0 z-40 backdrop-blur-sm bg-black/30 transition-opacity"
          onClick={() => setIsOpen(false)}
        />
      )}

      {/* Modal */}
      {isOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
          <div
            className="bg-white/95 backdrop-blur-lg rounded-2xl shadow-2xl w-full max-w-3xl flex flex-col overflow-visible"
            style={{ maxHeight: '85vh' }}
            onClick={(e) => e.stopPropagation()}
          >
            {/* Header */}
            <div className="flex items-center justify-between p-5 border-b border-gray-200">
              <h2 className="text-xl font-semibold text-gray-800">
                {searchType === 'ai' ? '⚡ AI Search' : searchType === 'classic' ? '🔍 Classic Search' : 'Search'}
              </h2>
              <button
                onClick={() => {
                  setIsOpen(false)
                  setQuery('')
                  setResponse('')
                  setSearchType(null)
                }}
                className="text-gray-500 hover:text-gray-700 transition"
              >
                <X size={28} />
              </button>
            </div>

            {/* Input */}
            <form onSubmit={handleSubmit} className="p-6 bg-white">
              {searchType === 'classic' ? (
                <div className="space-y-4">
                  {/* From Field */}
                  <div className="relative">
                    <div className="flex items-center gap-3 bg-gray-100 rounded-lg px-4 py-3">
                      <Navigation size={20} className="text-blue-600 flex-shrink-0" />
                      <input
                        ref={fromInputRef}
                        type="text"
                        value={fromLocation}
                        onChange={handleFromInputChange}
                        onFocus={() => {
                          setShowFromSuggestions(true)
                          setActiveField('from')
                        }}
                        placeholder="Your location"
                        className="flex-1 outline-none text-base bg-transparent"
                      />
                      {fromLocation && fromLocation !== 'Your Location' && (
                        <button
                          type="button"
                          onClick={() => {
                            setFromLocation('Your Location')
                            setFromSuggestions([])
                          }}
                          className="text-gray-400 hover:text-gray-600"
                        >
                          <X size={20} />
                        </button>
                      )}
                    </div>
                    
                    {/* From Suggestions */}
                    {showFromSuggestions && fromSuggestions.length > 0 && (
                      <div
                        ref={fromSuggestionsRef}
                        className="absolute top-full left-0 right-0 mt-2 bg-white rounded-lg shadow-2xl border border-gray-200 overflow-y-auto z-[100]"
                        style={{ maxHeight: '300px' }}
                      >
                        {fromSuggestions.map((suggestion) => (
                          <button
                            key={suggestion.place_id}
                            type="button"
                            onClick={() => handleSelectSuggestion(suggestion, 'from')}
                            className="w-full px-4 py-3 flex items-start gap-3 hover:bg-gray-50 transition text-left border-b border-gray-100 last:border-b-0"
                          >
                            <div className="mt-1 flex-shrink-0">
                              {suggestion.type === 'current_location' ? (
                                <Navigation size={20} className="text-blue-600" />
                              ) : (
                                <MapPin size={20} className="text-gray-600" />
                              )}
                            </div>
                            <div className="flex-1 min-w-0">
                              <p className="text-sm font-medium text-gray-900 truncate">
                                {suggestion.main_text}
                              </p>
                              {suggestion.secondary_text && (
                                <p className="text-sm text-gray-500 truncate">
                                  {suggestion.secondary_text}
                                </p>
                              )}
                            </div>
                          </button>
                        ))}
                      </div>
                    )}
                  </div>

                  {/* To Field */}
                  <div className="relative">
                    <div className="flex items-center gap-3 bg-gray-100 rounded-lg px-4 py-3">
                      <MapPin size={20} className="text-red-600 flex-shrink-0" />
                      <input
                        ref={toInputRef}
                        type="text"
                        value={toLocation}
                        onChange={handleToInputChange}
                        onFocus={() => {
                          setShowToSuggestions(true)
                          setActiveField('to')
                        }}
                        placeholder="Choose destination"
                        className="flex-1 outline-none text-base bg-transparent"
                      />
                      {toLocation && (
                        <button
                          type="button"
                          onClick={() => {
                            setToLocation('')
                            setToSuggestions([])
                          }}
                          className="text-gray-400 hover:text-gray-600"
                        >
                          <X size={20} />
                        </button>
                      )}
                    </div>
                    
                    {/* To Suggestions */}
                    {showToSuggestions && toSuggestions.length > 0 && (
                      <div
                        ref={toSuggestionsRef}
                        className="absolute top-full left-0 right-0 mt-2 bg-white rounded-lg shadow-2xl border border-gray-200 overflow-y-auto z-[100]"
                        style={{ maxHeight: '300px' }}
                      >
                        {toSuggestions.map((suggestion) => (
                          <button
                            key={suggestion.place_id}
                            type="button"
                            onClick={() => handleSelectSuggestion(suggestion, 'to')}
                            className="w-full px-4 py-3 flex items-start gap-3 hover:bg-gray-50 transition text-left border-b border-gray-100 last:border-b-0"
                          >
                            <div className="mt-1 flex-shrink-0">
                              <MapPin size={20} className="text-gray-600" />
                            </div>
                            <div className="flex-1 min-w-0">
                              <p className="text-sm font-medium text-gray-900 truncate">
                                {suggestion.main_text}
                              </p>
                              {suggestion.secondary_text && (
                                <p className="text-sm text-gray-500 truncate">
                                  {suggestion.secondary_text}
                                </p>
                              )}
                            </div>
                          </button>
                        ))}
                      </div>
                    )}
                  </div>

                  {/* Travel Mode Selector */}
                  <div className="flex items-center gap-2 py-2">
                    <button
                      type="button"
                      onClick={() => setTravelMode('driving')}
                      className={`flex-1 flex flex-col items-center justify-center gap-1 py-3 px-2 rounded-lg transition ${
                        travelMode === 'driving'
                          ? 'bg-blue-100 text-blue-700 border-2 border-blue-500'
                          : 'bg-gray-50 text-gray-600 hover:bg-gray-100'
                      }`}
                      title="Driving"
                    >
                      <Car size={24} />
                      <span className="text-xs font-medium">Car</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => setTravelMode('transit')}
                      className={`flex-1 flex flex-col items-center justify-center gap-1 py-3 px-2 rounded-lg transition ${
                        travelMode === 'transit'
                          ? 'bg-blue-100 text-blue-700 border-2 border-blue-500'
                          : 'bg-gray-50 text-gray-600 hover:bg-gray-100'
                      }`}
                      title="Public Transit"
                    >
                      <Bus size={24} />
                      <span className="text-xs font-medium">Transit</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => setTravelMode('walking')}
                      className={`flex-1 flex flex-col items-center justify-center gap-1 py-3 px-2 rounded-lg transition ${
                        travelMode === 'walking'
                          ? 'bg-blue-100 text-blue-700 border-2 border-blue-500'
                          : 'bg-gray-50 text-gray-600 hover:bg-gray-100'
                      }`}
                      title="Walking"
                    >
                      <Footprints size={24} />
                      <span className="text-xs font-medium">Walk</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => setTravelMode('bicycling')}
                      className={`flex-1 flex flex-col items-center justify-center gap-1 py-3 px-2 rounded-lg transition ${
                        travelMode === 'bicycling'
                          ? 'bg-blue-100 text-blue-700 border-2 border-blue-500'
                          : 'bg-gray-50 text-gray-600 hover:bg-gray-100'
                      }`}
                      title="Bicycling"
                    >
                      <Bike size={24} />
                      <span className="text-xs font-medium">Bike</span>
                    </button>
                  </div>

                  {/* Route Alternatives Display - COMMENTED OUT, SHOWING ONLY BEST ROUTE */}
                  {/* 
                  {showAlternatives && routeAlternatives.length > 0 && (
                    <div className="space-y-2 max-h-[300px] overflow-y-auto">
                      ...alternatives code...
                    </div>
                  )}
                  */}

                  {/* Submit Button */}
                  <Button
                    type="submit"
                    className="w-full bg-blue-600 hover:bg-blue-700 text-white text-base py-3"
                    disabled={isProcessing || !toLocation.trim()}
                  >
                    {isProcessing ? 'Searching...' : 'Search'}
                  </Button>
                </div>
              ) : (
                <div className="space-y-4">
                  <div className="flex items-center gap-3">
                    <input
                      type="text"
                      value={query}
                      onChange={(e) => setQuery(e.target.value)}
                      placeholder="Ask me anything... (e.g., 'What's the weather today?', 'Find restaurants nearby')"
                      className="flex-1 outline-none text-base px-4 py-3 bg-gray-100 rounded-lg"
                      autoFocus
                    />
                    <Button
                      type="button"
                      variant="ghost"
                      size="icon"
                      onClick={handleVoiceSearch}
                      className={`h-12 w-12 transition ${isListening ? 'bg-red-500 text-white' : 'text-gray-600 hover:bg-gray-200'}`}
                      title="Voice input"
                    >
                      <Mic size={22} />
                    </Button>
                    <Button
                      type="submit"
                      variant="ghost"
                      size="icon"
                      className="h-12 w-12 text-blue-600 hover:bg-blue-100"
                      title="Send"
                      disabled={isProcessing || !query.trim()}
                    >
                      <Send size={22} />
                    </Button>
                  </div>

                  {/* AI Response Display */}
                  {response && (
                    <div className={`p-4 rounded-lg border ${
                      response.startsWith('❌') 
                        ? 'bg-red-50 border-red-200' 
                        : response.startsWith('🔄')
                        ? 'bg-blue-50 border-blue-200'
                        : 'bg-green-50 border-green-200'
                    }`}>
                      <p className="text-sm text-gray-800 whitespace-pre-wrap">
                        {response}
                      </p>
                      {isProcessing && (
                        <div className="flex gap-1 justify-start mt-2">
                          <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                          <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                          <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                        </div>
                      )}
                    </div>
                  )}
                </div>
              )}
            </form>
          </div>
        </div>
      )}

      {/* Toast Notification */}
      {showToast && (
        <div className="fixed bottom-8 right-8 z-[200] animate-in fade-in slide-in-from-bottom-5 duration-300">
          <div className="bg-white/90 backdrop-blur-lg border border-gray-200 rounded-xl shadow-2xl p-4 max-w-md">
            <p className="text-gray-800 text-sm whitespace-pre-wrap">{toastMessage}</p>
          </div>
        </div>
      )}
    </>
  )
}