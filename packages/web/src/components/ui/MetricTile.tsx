'use client'

import { motion } from 'framer-motion'
import clsx from 'clsx'

interface MetricTileProps {
  value: string | number
  label: string
  trend?: 'up' | 'down' | 'stable'
  trendValue?: string
  icon?: string
  color?: 'cyber' | 'gold' | 'red' | 'green' | 'purple'
  sparkline?: number[]
  className?: string
}

const colorMap = {
  cyber: { text: 'text-cyber-blue', bg: 'bg-cyber-blue/10', border: 'border-cyber-blue/20' },
  gold: { text: 'text-grid-gold', bg: 'bg-grid-gold/10', border: 'border-grid-gold/20' },
  red: { text: 'text-emergency-red', bg: 'bg-emergency-red/10', border: 'border-emergency-red/20' },
  green: { text: 'text-env-green', bg: 'bg-env-green/10', border: 'border-env-green/20' },
  purple: { text: 'text-transport-purple', bg: 'bg-transport-purple/10', border: 'border-transport-purple/20' },
}

export function MetricTile({
  value,
  label,
  trend,
  trendValue,
  icon,
  color = 'cyber',
  sparkline,
  className,
}: MetricTileProps) {
  const c = colorMap[color]

  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className={clsx(
        'glass rounded-xl p-3 border',
        c.border,
        className
      )}
    >
      <div className="flex items-start justify-between">
        <div className="flex-1 min-w-0">
          {label && <p className="metric-label mb-0.5">{label}</p>}
          <p className={clsx('metric-value', c.text)}>{value}</p>
          {trend && (
            <div className="flex items-center gap-1 mt-1">
              <span className={clsx(
                'text-xs',
                trend === 'up' && 'text-env-green',
                trend === 'down' && 'text-emergency-red',
                trend === 'stable' && 'text-gray-400'
              )}>
                {trend === 'up' && '↑'}
                {trend === 'down' && '↓'}
                {trend === 'stable' && '→'}
              </span>
              {trendValue && (
                <span className="text-[10px] text-gray-500">{trendValue}</span>
              )}
            </div>
          )}
        </div>
        {icon && (
          <span className={clsx('text-lg', c.text)}>{icon}</span>
        )}
      </div>
      {sparkline && sparkline.length > 0 && (
        <div className="mt-2 h-8">
          <svg width="100%" height="32" viewBox={`0 0 ${sparkline.length * 4} 32`} className="overflow-visible">
            <polyline
              points={sparkline.map((v, i) => `${i * 4},${32 - (v / 100) * 28}`).join(' ')}
              fill="none"
              stroke={color === 'cyber' ? '#00d4ff' : color === 'gold' ? '#ffd700' : color === 'red' ? '#ff3333' : color === 'green' ? '#00ff88' : '#9933ff'}
              strokeWidth="1.5"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </div>
      )}
    </motion.div>
  )
}
