'use client'

import clsx from 'clsx'

interface StatusBadgeProps {
  status: 'online' | 'offline' | 'active' | 'idle' | 'processing' | 'error' | 'optimal' | 'good' | 'fair' | 'degraded' | 'critical'
  label?: string
  size?: 'sm' | 'md' | 'lg'
  pulse?: boolean
}

const statusColors: Record<string, string> = {
  online: 'bg-env-green',
  offline: 'bg-gray-500',
  active: 'bg-env-green',
  idle: 'bg-grid-gold',
  processing: 'bg-cyber-blue',
  error: 'bg-emergency-red',
  optimal: 'bg-env-green',
  good: 'bg-cyber-blue',
  fair: 'bg-grid-gold',
  degraded: 'bg-orange-500',
  critical: 'bg-emergency-red',
}

export function StatusBadge({ status, label, size = 'sm', pulse = true }: StatusBadgeProps) {
  const dotSize = { sm: 'w-1.5 h-1.5', md: 'w-2 h-2', lg: 'w-2.5 h-2.5' }
  const textSize = { sm: 'text-[10px]', md: 'text-xs', lg: 'text-sm' }

  return (
    <div className="flex items-center gap-1.5">
      <span
        className={clsx(
          'rounded-full',
          dotSize[size],
          statusColors[status],
          pulse && 'animate-pulse-dot'
        )}
      />
      {label && (
        <span className={clsx('text-gray-400 font-medium', textSize[size])}>
          {label}
        </span>
      )}
    </div>
  )
}
