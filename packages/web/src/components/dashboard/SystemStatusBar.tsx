'use client'

import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import clsx from 'clsx'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { useCivicStore } from '@/stores/civicStore'

interface SystemStatusBarProps {
  className?: string
}

export function SystemStatusBar({ className }: SystemStatusBarProps) {
  const [time, setTime] = useState(new Date())
  const { alerts, uptime } = useCivicStore()

  useEffect(() => {
    const id = setInterval(() => setTime(new Date()), 1000)
    return () => clearInterval(id)
  }, [])

  const activeAlerts = alerts.filter((a) => !a.acknowledged).length
  const criticalAlerts = alerts.filter((a) => a.severity === 'critical' && !a.acknowledged).length

  return (
    <motion.div
      initial={{ y: -20, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      className={clsx(
        'glass-strong rounded-xl px-4 py-2.5 flex items-center justify-between',
        className
      )}
    >
      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2">
          <span className="text-[10px] text-gray-500 uppercase tracking-wider">System</span>
          <StatusBadge status="online" label="ONLINE" size="sm" />
        </div>
        <div className="h-3 w-px bg-gray-800" />
        <div className="flex items-center gap-2">
          <span className="text-[10px] text-gray-500">Uptime</span>
          <span className="text-xs font-mono text-gray-300">{uptime}d</span>
        </div>
        <div className="h-3 w-px bg-gray-800" />
        <div className="flex items-center gap-2">
          <span className="text-[10px] text-gray-500">Alerts</span>
          <span className={clsx(
            'text-xs font-mono',
            criticalAlerts > 0 ? 'text-emergency-red' : activeAlerts > 0 ? 'text-grid-gold' : 'text-env-green'
          )}>
            {activeAlerts}
          </span>
          {criticalAlerts > 0 && (
            <span className="text-[9px] text-emergency-red bg-emergency-red/10 px-1 rounded">
              {criticalAlerts} critical
            </span>
          )}
        </div>
      </div>

      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2">
          <span className="text-[10px] text-gray-500">AI Agents</span>
          <span className="text-xs font-mono text-cyber-blue">14</span>
        </div>
        <div className="h-3 w-px bg-gray-800" />
        <span className="text-xs font-mono text-gray-400">
          {time.toLocaleTimeString('en-US', { hour12: false })}
        </span>
        <div className="hidden sm:block">
          <span className="text-[10px] text-gray-600">
            {time.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric', year: 'numeric' })}
          </span>
        </div>
      </div>
    </motion.div>
  )
}
