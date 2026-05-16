'use client'

import { useEffect, useRef, useState } from 'react'
import { motion } from 'framer-motion'
import clsx from 'clsx'

interface DataStreamProps {
  lines?: number
  className?: string
}

interface StreamLine {
  id: number
  text: string
  type: 'data' | 'event' | 'alert' | 'metric'
  timestamp: string
}

const DATA_TEMPLATES = [
  'GRID:SECTOR-7 FREQ:50.02Hz VOLT:229.8V LOAD:71.3%',
  'WATER:ZONE-4 FLOW:318L/s PRESS:4.18bar QUAL:98.2%',
  'TRAFFIC:I-95 VOL:2847 SPD:42km/h DENS:0.82',
  'ENV:AQI-82 TEMP:23.1C HUMID:54% WIND:12km/h',
  'AGENT:NEXUS STATE:PROC QUEUE:12 LATENCY:4ms',
  'SECURITY:SCAN-COMPLETE NODES:2847 THREATS:0',
  'ENERGY:LOAD-BALANCE SECTOR-3:+2.4% SECTOR-8:-1.1%',
  'HEALTH:ER-WAIT 24min BEDS:73% STAFF:92%',
  'COMMS:BANDWIDTH 78% LATENCY 8ms PKT-LOSS 0.01%',
  'TRANSIT:METRO ON-TIME:87% CAPACITY:62% INCIDENTS:1',
]

const TYPES: StreamLine['type'][] = ['data', 'event', 'alert', 'metric']

export function DataStream({ lines = 8, className }: DataStreamProps) {
  const [streamLines, setStreamLines] = useState<StreamLine[]>([])
  const counterRef = useRef(0)

  useEffect(() => {
    const addLine = () => {
      counterRef.current += 1
      const newLine: StreamLine = {
        id: counterRef.current,
        text: DATA_TEMPLATES[Math.floor(Math.random() * DATA_TEMPLATES.length)],
        type: TYPES[Math.floor(Math.random() * TYPES.length)],
        timestamp: new Date().toLocaleTimeString(),
      }
      setStreamLines((prev) => [...prev.slice(-(lines - 1)), newLine])
    }

    addLine()
    const id = setInterval(addLine, 1500)
    return () => clearInterval(id)
  }, [lines])

  return (
    <div className={clsx('font-mono text-[10px] leading-relaxed', className)}>
      {streamLines.map((line) => (
        <motion.div
          key={line.id}
          initial={{ opacity: 0, x: -20 }}
          animate={{ opacity: 1, x: 0 }}
          className={clsx(
            'flex items-center gap-2 py-0.5 border-b border-white/5 last:border-0',
            line.type === 'alert' && 'text-emergency-red',
            line.type === 'event' && 'text-grid-gold',
            line.type === 'metric' && 'text-env-green',
            line.type === 'data' && 'text-cyber-blue'
          )}
        >
          <span className="text-gray-600 w-16 flex-shrink-0">[{line.timestamp}]</span>
          <span className="truncate">{line.text}</span>
        </motion.div>
      ))}
    </div>
  )
}
