'use client'

import React, { useEffect, useState } from 'react'
import Image from 'next/image'

interface LogoAnimationProps {
  onComplete?: () => void
  duration?: number // Duration in milliseconds
}

export default function LogoAnimation({ 
  onComplete, 
  duration = 2500 
}: LogoAnimationProps) {
  const [isVisible, setIsVisible] = useState(true)
  const [animationPhase, setAnimationPhase] = useState<'fade-in' | 'pulse' | 'fade-out'>('fade-in')

  useEffect(() => {
    // Fade in phase (500ms)
    const fadeInTimer = setTimeout(() => {
      setAnimationPhase('pulse')
    }, 500)

    // Pulse phase (duration - 1000ms for fade in/out)
    const pulseTimer = setTimeout(() => {
      setAnimationPhase('fade-out')
    }, duration - 500)

    // Fade out and complete (500ms)
    const completeTimer = setTimeout(() => {
      setIsVisible(false)
      onComplete?.()
    }, duration)

    return () => {
      clearTimeout(fadeInTimer)
      clearTimeout(pulseTimer)
      clearTimeout(completeTimer)
    }
  }, [duration, onComplete])

  if (!isVisible) return null

  return (
    <div 
      className={`
        fixed inset-0 z-50 flex items-center justify-center bg-white
        transition-opacity duration-500
        ${animationPhase === 'fade-in' ? 'opacity-0 animate-fade-in' : ''}
        ${animationPhase === 'pulse' ? 'opacity-100' : ''}
        ${animationPhase === 'fade-out' ? 'opacity-0' : ''}
      `}
      style={{
        animation: animationPhase === 'fade-in' 
          ? 'fadeIn 500ms ease-in forwards' 
          : animationPhase === 'fade-out' 
          ? 'fadeOut 500ms ease-out forwards' 
          : undefined
      }}
    >
      {/* Animated Logo Container */}
      <div 
        className={`
          relative w-64 h-64 flex items-center justify-center
          ${animationPhase === 'pulse' ? 'animate-pulse-scale' : ''}
        `}
      >
        {/* Glow effect background */}
        <div 
          className="absolute inset-0 rounded-full bg-blue-400/20 blur-3xl"
          style={{
            animation: animationPhase === 'pulse' ? 'glow 1.5s ease-in-out infinite' : undefined
          }}
        />
        
        {/* Logo Image */}
        <div className="relative z-10">
          <Image
            src="/assets/path1.png"
            alt="App Logo"
            width={200}
            height={200}
            priority
            className="object-contain"
            style={{
              filter: 'drop-shadow(0 10px 20px rgba(59, 130, 246, 0.3))',
              width: 'auto',
              height: 'auto',
            }}
          />
        </div>

        {/* Rotating ring */}
        <div 
          className="absolute inset-0 rounded-full border-4 border-blue-500/30 border-t-blue-500"
          style={{
            animation: animationPhase === 'pulse' ? 'spin 2s linear infinite' : undefined
          }}
        />
      </div>

      {/* Loading text */}
      <div 
        className="absolute bottom-32 text-center"
        style={{
          animation: animationPhase === 'pulse' ? 'pulse 1.5s ease-in-out infinite' : undefined
        }}
      >
        <p className="text-xl font-semibold text-gray-700">Loading...</p>
        <div className="flex gap-1 justify-center mt-2">
          <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
          <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
          <div className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
        </div>
      </div>

      {/* Global keyframe animations */}
      <style jsx>{`
        @keyframes fadeIn {
          from { opacity: 0; }
          to { opacity: 1; }
        }

        @keyframes fadeOut {
          from { opacity: 1; }
          to { opacity: 0; }
        }

        @keyframes glow {
          0%, 100% {
            opacity: 0.2;
            transform: scale(1);
          }
          50% {
            opacity: 0.4;
            transform: scale(1.1);
          }
        }

        @keyframes spin {
          from { transform: rotate(0deg); }
          to { transform: rotate(360deg); }
        }

        @keyframes pulse {
          0%, 100% { opacity: 1; }
          50% { opacity: 0.5; }
        }

        .animate-pulse-scale {
          animation: pulseScale 1.5s ease-in-out infinite;
        }

        @keyframes pulseScale {
          0%, 100% {
            transform: scale(1);
          }
          50% {
            transform: scale(1.05);
          }
        }
      `}</style>
    </div>
  )
}
