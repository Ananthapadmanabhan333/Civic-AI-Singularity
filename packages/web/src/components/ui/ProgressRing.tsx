'use client'

import { motion } from 'framer-motion'
import clsx from 'clsx'

interface ProgressRingProps {
  value: number
  size?: number
  strokeWidth?: number
  color?: 'cyber' | 'gold' | 'red' | 'green' | 'purple'
  label?: string
  showValue?: boolean
  className?: string
}

const ringColors = {
  cyber: { stroke: '#00d4ff', bg: 'rgba(0,212,255,0.1)' },
  gold: { stroke: '#ffd700', bg: 'rgba(255,215,0,0.1)' },
  red: { stroke: '#ff3333', bg: 'rgba(255,51,51,0.1)' },
  green: { stroke: '#00ff88', bg: 'rgba(0,255,136,0.1)' },
  purple: { stroke: '#9933ff', bg: 'rgba(153,51,255,0.1)' },
}

export function ProgressRing({
  value,
  size = 80,
  strokeWidth = 6,
  color = 'cyber',
  label,
  showValue = true,
  className,
}: ProgressRingProps) {
  const colors = ringColors[color]
  const radius = (size - strokeWidth) / 2
  const circumference = radius * 2 * Math.PI
  const clampedValue = Math.min(100, Math.max(0, value))
  const offset = circumference - (clampedValue / 100) * circumference
  const center = size / 2

  return (
    <div className={clsx('flex flex-col items-center', className)}>
      <div className="relative" style={{ width: size, height: size }}>
        <svg width={size} height={size} className="transform -rotate-90">
          <circle
            cx={center}
            cy={center}
            r={radius}
            fill="none"
            stroke={colors.bg}
            strokeWidth={strokeWidth}
          />
          <motion.circle
            cx={center}
            cy={center}
            r={radius}
            fill="none"
            stroke={colors.stroke}
            strokeWidth={strokeWidth}
            strokeLinecap="round"
            strokeDasharray={circumference}
            initial={{ strokeDashoffset: circumference }}
            animate={{ strokeDashoffset: offset }}
            transition={{ duration: 1.5, ease: 'easeOut' }}
          />
        </svg>
        {showValue && (
          <div className="absolute inset-0 flex items-center justify-center">
            <span className={clsx('text-lg font-bold font-mono', `text-${color === 'cyber' ? 'cyber-blue' : color === 'gold' ? 'grid-gold' : color === 'red' ? 'emergency-red' : color === 'green' ? 'env-green' : 'transport-purple'}`)}>
              {Math.round(clampedValue)}%
            </span>
          </div>
        )}
      </div>
      {label && (
        <span className="text-[10px] text-gray-500 mt-1 uppercase tracking-wider">{label}</span>
      )}
    </div>
  )
}
