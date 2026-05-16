'use client'

import { motion } from 'framer-motion'
import clsx from 'clsx'

interface TickerItem {
  label: string
  value: string
  color?: string
}

interface TelemetryTickerProps {
  items?: TickerItem[]
  className?: string
}

const defaultItems: TickerItem[] = [
  { label: 'Grid Freq', value: '50.02 Hz', color: 'text-cyber-blue' },
  { label: 'Grid Load', value: '71.3%', color: 'text-grid-gold' },
  { label: 'Water Flow', value: '318 L/s', color: 'text-cyan-400' },
  { label: 'AQI', value: '82', color: 'text-env-green' },
  { label: 'Avg Speed', value: '42 km/h', color: 'text-transport-purple' },
  { label: 'Temp', value: '23.1°C', color: 'text-orange-400' },
  { label: 'Network', value: '4ms', color: 'text-env-green' },
  { label: 'Humidity', value: '54%', color: 'text-cyber-blue' },
  { label: 'Congestion', value: '45%', color: 'text-grid-gold' },
  { label: 'Uptime', value: '342d', color: 'text-gray-400' },
  { label: 'Connections', value: '12.5K', color: 'text-cyan-400' },
  { label: 'Renewable', value: '34%', color: 'text-env-green' },
]

export function TelemetryTicker({ items = defaultItems, className }: TelemetryTickerProps) {
  const tickerContent = (
    <div className="flex items-center gap-8 whitespace-nowrap">
      {items.map((item, i) => (
        <div key={i} className="flex items-center gap-2">
          <span className="text-[10px] text-gray-500">{item.label}:</span>
          <span className={clsx('text-[11px] font-bold font-mono', item.color || 'text-gray-300')}>
            {item.value}
          </span>
          <span className="text-gray-700">|</span>
        </div>
      ))}
    </div>
  )

  return (
    <div className={clsx('overflow-hidden relative', className)}>
      <div className="flex animate-ticker" style={{ width: 'fit-content' }}>
        <div className="flex-shrink-0">{tickerContent}</div>
        <div className="flex-shrink-0">{tickerContent}</div>
      </div>
    </div>
  )
}
