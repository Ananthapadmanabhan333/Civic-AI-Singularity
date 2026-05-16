'use client'

import { motion } from 'framer-motion'
import clsx from 'clsx'

interface GlassCardProps {
  children: React.ReactNode
  className?: string
  glow?: 'cyber' | 'gold' | 'red' | 'green' | 'purple' | 'none'
  hover?: boolean
  onClick?: () => void
  title?: string
  subtitle?: string
  action?: React.ReactNode
}

export function GlassCard({
  children,
  className,
  glow = 'none',
  hover = true,
  onClick,
  title,
  subtitle,
  action,
}: GlassCardProps) {
  const glowClass = {
    cyber: 'glow-border-cyber',
    gold: 'glow-border-gold',
    red: 'glow-border-red',
    green: 'glow-border-green',
    purple: 'glow-border-purple',
    none: 'glow-border',
  }

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      whileHover={hover ? { y: -2, transition: { duration: 0.2 } } : undefined}
      onClick={onClick}
      className={clsx(
        'glass rounded-xl p-4',
        glowClass[glow],
        hover && 'cursor-pointer',
        onClick && 'cursor-pointer',
        className
      )}
    >
      {(title || action) && (
        <div className="flex items-center justify-between mb-3">
          <div>
            {title && <h3 className="text-sm font-semibold text-gray-200">{title}</h3>}
            {subtitle && <p className="text-[10px] text-gray-500 mt-0.5">{subtitle}</p>}
          </div>
          {action && <div>{action}</div>}
        </div>
      )}
      {children}
    </motion.div>
  )
}
