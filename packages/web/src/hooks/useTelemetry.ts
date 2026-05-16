'use client'

import { useState, useEffect, useCallback } from 'react'
import type { TelemetryPoint } from '@/types'

interface TelemetryState {
  gridFrequency: number
  gridVoltage: number
  gridLoad: number
  renewablePercent: number
  waterPressure: number
  waterFlow: number
  avgTrafficSpeed: number
  congestionIndex: number
  airQualityIndex: number
  avgTemperature: number
  systemUptime: number
  activeConnections: number
  dataPoints: TelemetryPoint[]
}

function randomFluctuation(base: number, range: number): number {
  return base + (Math.random() - 0.5) * range
}

export function useTelemetry(intervalMs = 2000): TelemetryState & { timestamp: number } {
  const [state, setState] = useState<TelemetryState & { timestamp: number }>({
    gridFrequency: 50.0,
    gridVoltage: 230,
    gridLoad: 68,
    renewablePercent: 34,
    waterPressure: 4.2,
    waterFlow: 320,
    avgTrafficSpeed: 38,
    congestionIndex: 45,
    airQualityIndex: 85,
    avgTemperature: 22.5,
    systemUptime: 342,
    activeConnections: 12500,
    dataPoints: [],
    timestamp: Date.now(),
  })

  const update = useCallback(() => {
    setState((prev) => {
      const newPoint: TelemetryPoint = {
        timestamp: Date.now(),
        value: prev.gridLoad,
        label: 'grid-load',
      }
      const points = [...prev.dataPoints, newPoint].slice(-60)
      return {
        gridFrequency: +randomFluctuation(50.0, 0.3).toFixed(2),
        gridVoltage: +randomFluctuation(230, 5).toFixed(1),
        gridLoad: +randomFluctuation(68, 10).toFixed(1),
        renewablePercent: +randomFluctuation(34, 2).toFixed(1),
        waterPressure: +randomFluctuation(4.2, 0.2).toFixed(2),
        waterFlow: +randomFluctuation(320, 15).toFixed(1),
        avgTrafficSpeed: +randomFluctuation(38, 8).toFixed(1),
        congestionIndex: +randomFluctuation(45, 8).toFixed(1),
        airQualityIndex: Math.floor(randomFluctuation(85, 20)),
        avgTemperature: +randomFluctuation(22.5, 1.5).toFixed(1),
        systemUptime: prev.systemUptime + 1,
        activeConnections: Math.floor(randomFluctuation(12500, 500)),
        dataPoints: points,
        timestamp: Date.now(),
      }
    })
  }, [])

  useEffect(() => {
    update()
    const id = setInterval(update, intervalMs)
    return () => clearInterval(id)
  }, [intervalMs, update])

  return state
}
