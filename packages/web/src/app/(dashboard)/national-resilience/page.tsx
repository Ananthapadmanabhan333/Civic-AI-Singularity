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

const RESILIENCE_FACTORS = [
  { name: 'Infrastructure Hardening', score: 82, status: 'good' as const },
  { name: 'Emergency Response Capacity', score: 76, status: 'good' as const },
  { name: 'Supply Chain Redundancy', score: 71, status: 'fair' as const },
  { name: 'Communication Resilience', score: 94, status: 'optimal' as const },
  { name: 'Cyber Defense Posture', score: 90, status: 'optimal' as const },
  { name: 'Resource Stockpiles', score: 68, status: 'fair' as const },
]

const RESILIENCE_INITIATIVES = [
  { name: 'Grid Hardening Program', progress: 72, phase: 'Implementation', budget: '$12M' },
  { name: 'Flood Defense System', progress: 45, phase: 'Construction', budget: '$28M' },
  { name: 'Backup Comms Network', progress: 88, phase: 'Testing', budget: '$4.5M' },
  { name: 'Emergency Shelter Program', progress: 34, phase: 'Planning', budget: '$8M' },
  { name: 'Supply Chain Diversification', progress: 56, phase: 'Development', budget: '$6.2M' },
]

export default function NationalResiliencePage() {
  const avgResilience = Math.round(RESILIENCE_FACTORS.reduce((s, f) => s + f.score, 0) / RESILIENCE_FACTORS.length)

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-4">
      <div className="mb-2">
        <h1 className="text-lg font-bold">National Resilience</h1>
        <p className="text-xs text-gray-500 mt-0.5">Infrastructure hardening, continuity planning, and national preparedness</p>
      </div>

      <motion.div variants={item} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
        <MetricTile value={avgResilience} label="National Resilience Score" icon="🛡️" trend="up" trendValue="+3 pts" color="cyber" />
        <MetricTile value="5" label="Active Initiatives" icon="📋" trend="up" color="gold" />
        <MetricTile value="$58.7M" label="Total Investment" icon="💰" trend="up" color="green" />
        <MetricTile value="92%" label="Critical System Coverage" icon="✅" trend="up" color="green" />
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Resilience Factor Scores" subtitle="National preparedness assessment" glow="cyber">
          <div className="space-y-3">
            {RESILIENCE_FACTORS.map((factor) => (
              <div key={factor.name} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <div className="flex items-center gap-2">
                    <span className="text-gray-300">{factor.name}</span>
                    <StatusBadge status={factor.status} size="sm" />
                  </div>
                  <span className={`font-mono ${factor.score >= 85 ? 'text-env-green' : factor.score >= 70 ? 'text-cyber-blue' : 'text-grid-gold'}`}>
                    {factor.score}%
                  </span>
                </div>
                <div className="h-1.5 bg-gray-800 rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${factor.score}%` }}
                    transition={{ duration: 1 }}
                    className={`h-full rounded-full ${factor.score >= 85 ? 'bg-env-green' : factor.score >= 70 ? 'bg-cyber-blue' : 'bg-grid-gold'}`}
                  />
                </div>
              </div>
            ))}
          </div>
        </GlassCard>

        <GlassCard title="Resilience Initiatives" subtitle="Progress and investment tracking" glow="gold">
          <div className="space-y-3">
            {RESILIENCE_INITIATIVES.map((init) => (
              <div key={init.name} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-gray-300">{init.name}</span>
                  <div className="flex items-center gap-2">
                    <span className="text-gray-500">{init.phase}</span>
                    <span className="text-grid-gold">{init.budget}</span>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <div className="flex-1 h-2 bg-gray-800 rounded-full overflow-hidden">
                    <motion.div
                      initial={{ width: 0 }}
                      animate={{ width: `${init.progress}%` }}
                      transition={{ duration: 1 }}
                      className="h-full rounded-full bg-grid-gold"
                    />
                  </div>
                  <span className="text-[10px] text-gray-500 w-8">{init.progress}%</span>
                </div>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item}>
        <GlassCard title="Critical Infrastructure Coverage" subtitle="Resilience by sector" glow="green">
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-6 gap-4">
            {[
              { name: 'Energy', score: 88 },
              { name: 'Water', score: 82 },
              { name: 'Transport', score: 74 },
              { name: 'Comms', score: 95 },
              { name: 'Healthcare', score: 80 },
              { name: 'Food Supply', score: 71 },
            ].map((sector) => (
              <div key={sector.name} className="text-center">
                <ProgressRing value={sector.score} size={70} color={sector.score >= 85 ? 'green' : sector.score >= 75 ? 'cyber' : 'gold'} />
                <p className="text-[10px] text-gray-400 mt-1">{sector.name}</p>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>
    </motion.div>
  )
}
