'use client'

import { useState, useEffect, useCallback } from 'react'
import type { Alert, AlertSeverity } from '@/types'
import { useCivicStore } from '@/stores/civicStore'

const ALERT_TYPES = [
  { title: 'Grid Fluctuation Detected', message: 'Minor frequency variation in distribution network', severity: 'low' as AlertSeverity, sector: 'energy' as const },
  { title: 'Traffic Flow Anomaly', message: 'Unexpected congestion pattern on arterial routes', severity: 'medium' as AlertSeverity, sector: 'transport' as const },
  { title: 'Water Quality Alert', message: 'Turbidity levels elevated in treatment plant', severity: 'high' as AlertSeverity, sector: 'water' as const },
  { title: 'Network Latency Spike', message: 'Increased latency in communication backbone', severity: 'medium' as AlertSeverity, sector: 'communications' as const },
  { title: 'Hospital Resource Alert', message: 'Blood supply low at regional centers', severity: 'high' as AlertSeverity, sector: 'healthcare' as const },
  { title: 'Air Quality Degradation', message: 'PM2.5 levels rising in industrial corridor', severity: 'medium' as AlertSeverity, sector: 'energy' as const },
  { title: 'Infrastructure Health Check', message: 'Routine systems all nominal', severity: 'info' as AlertSeverity, sector: 'communications' as const },
  { title: 'Cyber Threat Attempt Blocked', message: 'Perimeter defense neutralized probe', severity: 'low' as AlertSeverity, sector: 'public-safety' as const },
]

interface RealtimeState {
  lastEvent: Alert | null
  eventCount: number
  isConnected: boolean
}

export function useRealtime(intervalMs = 8000): RealtimeState {
  const addAlert = useCivicStore((s) => s.addAlert)
  const [state, setState] = useState<RealtimeState>({
    lastEvent: null,
    eventCount: 0,
    isConnected: true,
  })

  const generate = useCallback(() => {
    if (Math.random() > 0.4) return
    const template = ALERT_TYPES[Math.floor(Math.random() * ALERT_TYPES.length)]
    const alert: Alert = {
      id: `rt-${Date.now()}-${Math.random().toString(36).slice(2, 6)}`,
      severity: template.severity,
      title: template.title,
      message: template.message,
      timestamp: Date.now(),
      sector: template.sector,
      acknowledged: false,
      source: ['Nexus', 'Aether', 'Meridian', 'Sentinel', 'Oculus', 'Terra'][Math.floor(Math.random() * 6)],
    }
    addAlert(alert)
    setState((prev) => ({
      lastEvent: alert,
      eventCount: prev.eventCount + 1,
      isConnected: true,
    }))
  }, [addAlert])

  useEffect(() => {
    const id = setInterval(generate, intervalMs)
    return () => clearInterval(id)
  }, [intervalMs, generate])

  return state
}
