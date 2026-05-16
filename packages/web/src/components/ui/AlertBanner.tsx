'use client'

import { motion, AnimatePresence } from 'framer-motion'
import clsx from 'clsx'

interface AlertBannerProps {
  severity: 'critical' | 'high' | 'medium' | 'low' | 'info'
  title: string
  message?: string
  onDismiss?: () => void
  timestamp?: string
}

const severityConfig = {
  critical: { border: 'border-emergency-red/50', bg: 'bg-emergency-red/10', icon: '⬤', text: 'text-emergency-red', label: 'CRITICAL' },
  high: { border: 'border-orange-500/50', bg: 'bg-orange-500/10', icon: '◆', text: 'text-orange-400', label: 'HIGH' },
  medium: { border: 'border-grid-gold/50', bg: 'bg-grid-gold/10', icon: '▲', text: 'text-grid-gold', label: 'MEDIUM' },
  low: { border: 'border-cyber-blue/30', bg: 'bg-cyber-blue/5', icon: '●', text: 'text-cyber-blue', label: 'LOW' },
  info: { border: 'border-gray-500/30', bg: 'bg-gray-500/5', icon: '○', text: 'text-gray-400', label: 'INFO' },
}

export function AlertBanner({ severity, title, message, onDismiss, timestamp }: AlertBannerProps) {
  const cfg = severityConfig[severity]

  return (
    <AnimatePresence>
      <motion.div
        initial={{ opacity: 0, height: 0, y: -10 }}
        animate={{ opacity: 1, height: 'auto', y: 0 }}
        exit={{ opacity: 0, height: 0 }}
        className={clsx(
          'border-l-2 rounded-r-lg px-3 py-2 mb-1',
          cfg.border, cfg.bg
        )}
      >
        <div className="flex items-start justify-between gap-2">
          <div className="flex items-start gap-2 min-w-0">
            <span className={clsx('text-xs mt-0.5', cfg.text)}>{cfg.icon}</span>
            <div className="min-w-0">
              <div className="flex items-center gap-2">
                <span className={clsx('text-[10px] font-bold tracking-wider', cfg.text)}>{cfg.label}</span>
                <span className="text-xs text-gray-200 truncate">{title}</span>
              </div>
              {message && (
                <p className="text-[10px] text-gray-400 mt-0.5 line-clamp-2">{message}</p>
              )}
            </div>
          </div>
          <div className="flex items-center gap-2 flex-shrink-0">
            {timestamp && <span className="text-[10px] text-gray-600">{timestamp}</span>}
            {onDismiss && (
              <button onClick={onDismiss} className="text-gray-600 hover:text-gray-300 text-xs">
                ✕
              </button>
            )}
          </div>
        </div>
      </motion.div>
    </AnimatePresence>
  )
}
