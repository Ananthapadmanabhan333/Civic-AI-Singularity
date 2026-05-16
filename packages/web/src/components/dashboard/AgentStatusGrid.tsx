'use client'

import { motion } from 'framer-motion'
import clsx from 'clsx'
import { StatusBadge } from '@/components/ui/StatusBadge'
import type { Agent } from '@/types'

interface AgentStatusGridProps {
  agents?: Agent[]
  className?: string
  limit?: number
}

const categoryColors: Record<string, string> = {
  infrastructure: 'border-l-cyber-blue',
  environment: 'border-l-env-green',
  transport: 'border-l-transport-purple',
  governance: 'border-l-grid-gold',
  emergency: 'border-l-emergency-red',
  analytics: 'border-l-cyan-400',
  security: 'border-l-purple-400',
}

export function AgentStatusGrid({ agents, className, limit }: AgentStatusGridProps) {
  const displayAgents = agents ? (limit ? agents.slice(0, limit) : agents) : []

  if (displayAgents.length === 0) {
    return (
      <div className={clsx('text-center py-8 text-gray-500 text-xs', className)}>
        No agent data available
      </div>
    )
  }

  return (
    <div className={clsx('grid grid-cols-1 sm:grid-cols-2 gap-2', className)}>
      {displayAgents.map((agent, i) => (
        <motion.div
          key={agent.id}
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: i * 0.05 }}
          className={clsx(
            'glass rounded-lg p-3 border-l-2 border border-cyber-blue/10',
            categoryColors[agent.category] || 'border-l-gray-500'
          )}
        >
          <div className="flex items-center justify-between mb-1">
            <div className="flex items-center gap-2">
              <span className="text-sm font-semibold text-gray-200">{agent.name}</span>
              <StatusBadge status={agent.status} size="sm" />
            </div>
            <span className={clsx(
              'text-[10px] px-1.5 py-0.5 rounded',
              agent.confidence >= 95 ? 'bg-env-green/10 text-env-green' :
              agent.confidence >= 85 ? 'bg-grid-gold/10 text-grid-gold' :
              'bg-emergency-red/10 text-emergency-red'
            )}>
              {agent.confidence}%
            </span>
          </div>
          <p className="text-[10px] text-gray-500 capitalize mb-1.5">{agent.category}</p>
          <div className="flex items-center justify-between text-[10px]">
            <span className="text-gray-500">{agent.decisions.toLocaleString()} decisions</span>
            <span className="text-gray-500">Mem: {agent.memoryUsage}%</span>
          </div>
        </motion.div>
      ))}
    </div>
  )
}
