'use client'

import { motion } from 'framer-motion'
import clsx from 'clsx'

interface HealthBar {
  label: string
  score: number
  color: string
}

interface InfrastructureHealthChartProps {
  data?: HealthBar[]
  className?: string
}

const defaultData: HealthBar[] = [
  { label: 'Energy Grid', score: 87, color: 'bg-cyber-blue' },
  { label: 'Water', score: 93, color: 'bg-cyan-400' },
  { label: 'Transport', score: 71, color: 'bg-transport-purple' },
  { label: 'Healthcare', score: 84, color: 'bg-grid-gold' },
  { label: 'Comms', score: 96, color: 'bg-env-green' },
  { label: 'Waste', score: 82, color: 'bg-orange-400' },
]

export function InfrastructureHealthChart({ data = defaultData, className }: InfrastructureHealthChartProps) {
  return (
    <div className={clsx('space-y-2', className)}>
      {data.map((bar, i) => (
        <div key={bar.label} className="space-y-1">
          <div className="flex items-center justify-between text-xs">
            <span className="text-gray-400">{bar.label}</span>
            <span className={clsx('font-mono font-bold', bar.color.replace('bg-', 'text-'))}>{bar.score}%</span>
          </div>
          <div className="h-2 bg-gray-800 rounded-full overflow-hidden">
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${bar.score}%` }}
              transition={{ duration: 1, delay: i * 0.1, ease: 'easeOut' }}
              className={clsx('h-full rounded-full', bar.color)}
              style={{ boxShadow: `0 0 8px ${bar.color === 'bg-cyber-blue' ? 'rgba(0,212,255,0.3)' : bar.color === 'bg-env-green' ? 'rgba(0,255,136,0.3)' : bar.color === 'bg-transport-purple' ? 'rgba(153,51,255,0.3)' : bar.color === 'bg-grid-gold' ? 'rgba(255,215,0,0.3)' : bar.color === 'bg-orange-400' ? 'rgba(255,165,0,0.3)' : 'rgba(0,255,255,0.3)'}` }}
            />
          </div>
        </div>
      ))}
    </div>
  )
}
