'use client'

import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/GlassCard'
import { MetricTile } from '@/components/ui/MetricTile'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { ProgressRing } from '@/components/ui/ProgressRing'

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.05 } },
}

const item = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0 },
}

const UTILITY_METRICS = [
  { name: 'Power Distribution', efficiency: 94, load: 71, status: 'optimal' as const },
  { name: 'Water Supply', efficiency: 89, load: 68, status: 'good' as const },
  { name: 'Gas Network', efficiency: 92, load: 55, status: 'optimal' as const },
  { name: 'Waste Processing', efficiency: 78, load: 82, status: 'fair' as const },
  { name: 'District Heating', efficiency: 87, load: 63, status: 'good' as const },
  { name: 'Street Lighting', efficiency: 96, load: 42, status: 'optimal' as const },
]

const OPTIMIZATIONS = [
  { action: 'Load balanced Sectors 3-8', saving: '2.4 MWh', status: 'completed' as const, agent: 'Flux' },
  { action: 'Water pressure optimization Z-4', saving: '12%', status: 'in-progress' as const, agent: 'Terra' },
  { action: 'Waste collection route optimization', saving: '18% fuel', status: 'completed' as const, agent: 'Meridian' },
  { action: 'HVAC schedule adjustment - Govt buildings', saving: '8.2 MWh', status: 'pending' as const, agent: 'Nexus' },
  { action: 'Grid frequency regulation tuning', saving: '1.8 MWh', status: 'completed' as const, agent: 'Flux' },
]

export default function UtilityOptimizationPage() {
  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-4">
      <div className="mb-2">
        <h1 className="text-lg font-bold">Utility Optimization</h1>
        <p className="text-xs text-gray-500 mt-0.5">AI-driven resource efficiency and load management</p>
      </div>

      <motion.div variants={item} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
        <MetricTile value="89.3%" label="Avg Utility Efficiency" icon="⚡" trend="up" trendValue="+2.1%" color="green" />
        <MetricTile value="12.4 MWh" label="Energy Saved Today" icon="💡" trend="up" color="cyber" />
        <MetricTile value="8" label="Active Optimizations" icon="🔄" trend="up" color="gold" />
        <MetricTile value="$42K" label="Cost Savings Today" icon="💰" trend="up" color="green" />
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Utility Network Efficiency" subtitle="Sector performance overview" glow="cyber">
          <div className="space-y-3">
            {UTILITY_METRICS.map((util) => (
              <div key={util.name} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <div className="flex items-center gap-2">
                    <span className="text-gray-300">{util.name}</span>
                    <StatusBadge status={util.status} size="sm" />
                  </div>
                  <span className="text-cyber-blue font-mono">{util.efficiency}%</span>
                </div>
                <div className="flex items-center gap-2">
                  <div className="flex-1 h-1.5 bg-gray-800 rounded-full overflow-hidden">
                    <motion.div initial={{ width: 0 }} animate={{ width: `${util.efficiency}%` }} transition={{ duration: 1 }} className="h-full rounded-full bg-cyber-blue" />
                  </div>
                  <span className="text-[9px] text-gray-500 w-12 text-right">Load: {util.load}%</span>
                </div>
              </div>
            ))}
          </div>
        </GlassCard>

        <GlassCard title="Optimization Actions" subtitle="AI-recommended improvements" glow="green">
          <div className="space-y-2">
            {OPTIMIZATIONS.map((opt, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.05 }}
                className="flex items-center justify-between py-2 border-b border-white/5 last:border-0"
              >
                <div className="flex-1 min-w-0">
                  <p className="text-xs text-gray-300 truncate">{opt.action}</p>
                  <p className="text-[10px] text-gray-500">By {opt.agent} • Save: {opt.saving}</p>
                </div>
                <StatusBadge status={opt.status === 'completed' ? 'online' : opt.status === 'in-progress' ? 'processing' : 'idle'} label={opt.status} size="sm" />
              </motion.div>
            ))}
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item}>
        <GlassCard title="Load Distribution" subtitle="Current utility loads by sector" glow="gold">
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-6 gap-3">
            {UTILITY_METRICS.map((util) => (
              <div key={util.name} className="text-center">
                <ProgressRing value={util.load} size={70} color={util.load > 80 ? 'red' : util.load > 65 ? 'gold' : 'green'} />
                <p className="text-[10px] text-gray-400 mt-1">{util.name}</p>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>
    </motion.div>
  )
}
