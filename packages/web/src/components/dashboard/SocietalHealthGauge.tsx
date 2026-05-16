'use client'

import { motion } from 'framer-motion'
import clsx from 'clsx'

interface SocietalHealthGaugeProps {
  value?: number
  size?: number
  className?: string
}

function getScoreColor(value: number): string {
  if (value >= 85) return 'text-env-green'
  if (value >= 70) return 'text-cyber-blue'
  if (value >= 55) return 'text-grid-gold'
  if (value >= 40) return 'text-orange-400'
  return 'text-emergency-red'
}

function getScoreGlow(value: number): string {
  if (value >= 85) return '0 0 30px rgba(0,255,136,0.3)'
  if (value >= 70) return '0 0 30px rgba(0,212,255,0.3)'
  if (value >= 55) return '0 0 30px rgba(255,215,0,0.3)'
  if (value >= 40) return '0 0 30px rgba(255,165,0,0.3)'
  return '0 0 30px rgba(255,51,51,0.3)'
}

function getStrokeColor(value: number): string {
  if (value >= 85) return '#00ff88'
  if (value >= 70) return '#00d4ff'
  if (value >= 55) return '#ffd700'
  if (value >= 40) return '#ff8c00'
  return '#ff3333'
}

export function SocietalHealthGauge({ value = 78, size = 180, className }: SocietalHealthGaugeProps) {
  const strokeWidth = 10
  const radius = (size - strokeWidth) / 2
  const circumference = radius * 2 * Math.PI
  const offset = circumference - (value / 100) * circumference
  const center = size / 2

  const subMetrics = [
    { label: 'Education', value: 82 },
    { label: 'Healthcare', value: 76 },
    { label: 'Safety', value: 84 },
    { label: 'Environment', value: 71 },
    { label: 'Infrastructure', value: 80 },
    { label: 'Economy', value: 73 },
  ]

  return (
    <div className={clsx('flex flex-col items-center', className)}>
      <div className="relative" style={{ width: size, height: size }}>
        <svg width={size} height={size} className="transform -rotate-90">
          <defs>
            <linearGradient id="gaugeGradient" x1="0%" y1="0%" x2="100%" y2="0%">
              <stop offset="0%" stopColor="#ff3333" />
              <stop offset="25%" stopColor="#ff8c00" />
              <stop offset="50%" stopColor="#ffd700" />
              <stop offset="75%" stopColor="#00d4ff" />
              <stop offset="100%" stopColor="#00ff88" />
            </linearGradient>
          </defs>
          <circle
            cx={center}
            cy={center}
            r={radius}
            fill="none"
            stroke="rgba(255,255,255,0.05)"
            strokeWidth={strokeWidth}
          />
          <motion.circle
            cx={center}
            cy={center}
            r={radius}
            fill="none"
            stroke="url(#gaugeGradient)"
            strokeWidth={strokeWidth}
            strokeLinecap="round"
            strokeDasharray={circumference}
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset: offset }}
            transition={{ duration: 2, ease: 'easeOut' }}
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <motion.span
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ type: 'spring', stiffness: 100, delay: 0.5 }}
            className={clsx('text-4xl font-bold font-mono', getScoreColor(value))}
            style={{ textShadow: getScoreGlow(value) }}
          >
            {value}
          </motion.span>
          <span className="text-xs text-gray-500 mt-1">SOCIETAL</span>
          <span className="text-[10px] text-gray-600">Health Score</span>
        </div>
      </div>

      <div className="grid grid-cols-3 gap-2 mt-4 w-full">
        {subMetrics.map((m) => (
          <div key={m.label} className="text-center">
            <p className="text-lg font-bold font-mono text-gray-300">{m.value}</p>
            <p className="text-[9px] text-gray-500 uppercase tracking-wider">{m.label}</p>
          </div>
        ))}
      </div>
    </div>
  )
}
