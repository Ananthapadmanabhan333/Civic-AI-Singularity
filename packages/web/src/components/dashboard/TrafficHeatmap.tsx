'use client'

import clsx from 'clsx'

interface TrafficHeatmapProps {
  className?: string
}

const ZONES = [
  'Downtown', 'Midtown', 'Uptown', 'Suburbs',
  'Industrial', 'Commercial', 'Residential', 'Waterfront',
  'Tech Hub', 'Airport', 'Port', 'University',
]

function getCongestionLevel(zone: string): number {
  const seed = zone.length + zone.charCodeAt(0)
  return ((seed * 7 + 13) % 100)
}

function getColorClass(value: number): string {
  if (value >= 80) return 'bg-emergency-red/80 border-emergency-red/30'
  if (value >= 60) return 'bg-orange-500/70 border-orange-500/25'
  if (value >= 40) return 'bg-grid-gold/60 border-grid-gold/20'
  if (value >= 20) return 'bg-cyber-blue/50 border-cyber-blue/15'
  return 'bg-env-green/40 border-env-green/15'
}

function getTextColor(value: number): string {
  if (value >= 80) return 'text-emergency-red'
  if (value >= 60) return 'text-orange-400'
  if (value >= 40) return 'text-grid-gold'
  if (value >= 20) return 'text-cyber-blue'
  return 'text-env-green'
}

export function TrafficHeatmap({ className }: TrafficHeatmapProps) {
  return (
    <div className={clsx('space-y-1', className)}>
      <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-1.5">
        {ZONES.map((zone) => {
          const congestion = getCongestionLevel(zone)
          return (
            <div
              key={zone}
              className={clsx(
                'rounded-lg border p-2 text-center transition-all hover:scale-105',
                getColorClass(congestion)
              )}
            >
              <p className="text-[10px] text-gray-300 truncate">{zone}</p>
              <p className={clsx('text-xs font-bold font-mono mt-0.5', getTextColor(congestion))}>
                {congestion}%
              </p>
            </div>
          )
        })}
      </div>
      <div className="flex items-center justify-between pt-1">
        <div className="flex items-center gap-2">
          <span className="w-2 h-2 rounded-full bg-env-green/80" />
          <span className="text-[9px] text-gray-500">Low</span>
          <span className="w-2 h-2 rounded-full bg-cyber-blue/80" />
          <span className="text-[9px] text-gray-500">Moderate</span>
          <span className="w-2 h-2 rounded-full bg-grid-gold/80" />
          <span className="text-[9px] text-gray-500">High</span>
          <span className="w-2 h-2 rounded-full bg-emergency-red/80" />
          <span className="text-[9px] text-gray-500">Severe</span>
        </div>
      </div>
    </div>
  )
}
