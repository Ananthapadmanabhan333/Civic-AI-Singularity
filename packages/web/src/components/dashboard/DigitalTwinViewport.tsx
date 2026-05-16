'use client'

import { motion } from 'framer-motion'
import clsx from 'clsx'

interface DigitalTwinViewportProps {
  className?: string
}

export function DigitalTwinViewport({ className }: DigitalTwinViewportProps) {
  const buildings = Array.from({ length: 30 }, (_, i) => ({
    id: i,
    x: Math.random() * 90 + 5,
    y: Math.random() * 80 + 10,
    height: 20 + Math.random() * 80,
    width: 8 + Math.random() * 16,
    color: [
      'rgba(0,212,255,0.15)',
      'rgba(0,255,136,0.12)',
      'rgba(153,51,255,0.12)',
      'rgba(255,215,0,0.1)',
      'rgba(255,51,51,0.1)',
    ][Math.floor(Math.random() * 5)],
    hasLight: Math.random() > 0.4,
  }))

  const roads = [
    { x1: 50, y1: 0, x2: 50, y2: 100, label: 'Main Corridor' },
    { x1: 0, y1: 50, x2: 100, y2: 50, label: 'Cross Axis' },
    { x1: 25, y1: 0, x2: 25, y2: 100, label: 'Sector 7' },
    { x1: 75, y1: 0, x2: 75, y2: 100, label: 'Tech Corridor' },
  ]

  return (
    <div className={clsx('relative overflow-hidden rounded-xl', className)}>
      <div
        className="absolute inset-0"
        style={{
          perspective: '800px',
          perspectiveOrigin: '50% 50%',
        }}
      >
        <motion.div
          initial={{ rotateX: 20, scale: 0.9, opacity: 0 }}
          animate={{ rotateX: 20, scale: 1, opacity: 1 }}
          transition={{ duration: 1.5, ease: 'easeOut' }}
          className="w-full h-full"
          style={{
            transformStyle: 'preserve-3d',
            transform: 'rotateX(20deg)',
          }}
        >
          {/* Ground plane */}
          <div className="absolute inset-0 bg-gradient-to-b from-gray-900 to-gray-950 rounded-xl" />

          {/* Grid lines */}
          <svg className="absolute inset-0 w-full h-full" style={{ opacity: 0.3 }}>
            <defs>
              <pattern id="cityGrid" width="20" height="20" patternUnits="userSpaceOnUse">
                <path d="M 20 0 L 0 0 0 20" fill="none" stroke="rgba(0,212,255,0.08)" strokeWidth="0.5" />
              </pattern>
            </defs>
            <rect width="100%" height="100%" fill="url(#cityGrid)" />
          </svg>

          {/* Roads */}
          {roads.map((road) => (
            <div
              key={road.label}
              className="absolute bg-cyber-blue/5 border border-cyber-blue/10"
              style={{
                left: `${road.x1 - 2}%`,
                top: `${Math.min(road.y1, road.y2)}%`,
                width: road.x1 === road.x2 ? '4%' : '100%',
                height: road.y1 === road.y2 ? '4%' : '100%',
              }}
            >
              <span className="absolute text-[6px] text-cyber-blue/30 whitespace-nowrap"
                style={road.x1 === road.x2 ? { top: '50%', left: '50%', transform: 'translate(-50%,-50%) rotate(90deg)' } : { top: '50%', left: '50%', transform: 'translate(-50%,-50%)' }}
              >
                {road.label}
              </span>
            </div>
          ))}

          {/* Buildings */}
          {buildings.map((b) => (
            <motion.div
              key={b.id}
              initial={{ scaleY: 0, opacity: 0 }}
              animate={{ scaleY: 1, opacity: 1 }}
              transition={{ duration: 0.5, delay: b.id * 0.03 }}
              className="absolute"
              style={{
                left: `${b.x}%`,
                bottom: `${b.y}%`,
                width: `${b.width}px`,
                height: `${b.height}px`,
                backgroundColor: b.color,
                borderTop: '1px solid rgba(0,212,255,0.1)',
                borderLeft: '1px solid rgba(0,212,255,0.05)',
                transformOrigin: 'bottom center',
                transformStyle: 'preserve-3d',
              }}
            >
              {b.hasLight && (
                <motion.div
                  animate={{ opacity: [0.3, 0.8, 0.3] }}
                  transition={{ duration: 2 + Math.random() * 3, repeat: Infinity }}
                  className="absolute top-1 left-1/2 -translate-x-1/2 w-1 h-1 bg-grid-gold/40 rounded-full"
                />
              )}
            </motion.div>
          ))}

          {/* Scanning line */}
          <motion.div
            animate={{ top: ['0%', '100%', '0%'] }}
            transition={{ duration: 4, repeat: Infinity, ease: 'linear' }}
            className="absolute left-0 right-0 h-[2px] bg-gradient-to-r from-transparent via-cyber-blue/30 to-transparent"
            style={{ filter: 'blur(1px)' }}
          />
        </motion.div>
      </div>

      {/* HUD overlay */}
      <div className="absolute top-2 left-2 flex items-center gap-2">
        <span className="w-1.5 h-1.5 rounded-full bg-env-green animate-pulse-dot" />
        <span className="text-[9px] text-gray-400 font-mono">3D VIEW ACTIVE</span>
      </div>
      <div className="absolute top-2 right-2">
        <span className="text-[9px] text-gray-600 font-mono">{buildings.length} entities | 360°</span>
      </div>
      <div className="absolute bottom-2 left-2 right-2 flex justify-between">
        <div className="flex items-center gap-3">
          <div className="flex items-center gap-1">
            <div className="w-1 h-1 rounded-full bg-cyber-blue" />
            <span className="text-[8px] text-gray-600">Infrastructure</span>
          </div>
          <div className="flex items-center gap-1">
            <div className="w-1 h-1 rounded-full bg-env-green" />
            <span className="text-[8px] text-gray-600">Environment</span>
          </div>
          <div className="flex items-center gap-1">
            <div className="w-1 h-1 rounded-full bg-transport-purple" />
            <span className="text-[8px] text-gray-600">Transport</span>
          </div>
        </div>
        <span className="text-[8px] text-gray-700">CIVIC-AI DIGITAL TWIN v3.2</span>
      </div>
    </div>
  )
}
