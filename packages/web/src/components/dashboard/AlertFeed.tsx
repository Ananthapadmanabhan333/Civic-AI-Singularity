'use client'

import { useRef, useEffect } from 'react'
import { motion } from 'framer-motion'
import clsx from 'clsx'
import { AlertBanner } from '@/components/ui/AlertBanner'
import type { Alert } from '@/types'

interface AlertFeedProps {
  alerts?: Alert[]
  maxHeight?: string
  className?: string
  onDismiss?: (id: string) => void
}

export function AlertFeed({ alerts = [], maxHeight = '400px', className, onDismiss }: AlertFeedProps) {
  const containerRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (containerRef.current) {
      containerRef.current.scrollTop = 0
    }
  }, [alerts.length])

  const formatTimestamp = (ts: number) => {
    const diff = Date.now() - ts
    if (diff < 60000) return 'just now'
    if (diff < 3600000) return `${Math.floor(diff / 60000)}m ago`
    if (diff < 86400000) return `${Math.floor(diff / 3600000)}h ago`
    return `${Math.floor(diff / 86400000)}d ago`
  }

  return (
    <div
      ref={containerRef}
      className={clsx('overflow-y-auto space-y-1', className)}
      style={{ maxHeight }}
    >
      {alerts.length === 0 ? (
        <div className="text-center py-8">
          <p className="text-gray-500 text-xs">No active alerts</p>
          <p className="text-gray-600 text-[10px] mt-1">System nominal</p>
        </div>
      ) : (
        <motion.div
          initial="hidden"
          animate="visible"
          variants={{
            visible: { transition: { staggerChildren: 0.05 } },
          }}
        >
          {alerts.map((alert) => (
            <motion.div
              key={alert.id}
              variants={{
                hidden: { opacity: 0, x: -20 },
                visible: { opacity: 1, x: 0 },
              }}
            >
              <AlertBanner
                severity={alert.severity}
                title={alert.title}
                message={alert.message}
                timestamp={formatTimestamp(alert.timestamp)}
                onDismiss={onDismiss ? () => onDismiss(alert.id) : undefined}
              />
            </motion.div>
          ))}
        </motion.div>
      )}
    </div>
  )
}
