'use client'

import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/GlassCard'
import { MetricTile } from '@/components/ui/MetricTile'
import { StatusBadge } from '@/components/ui/StatusBadge'

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.05 } },
}

const item = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0 },
}

const BEHAVIOR_METRICS = [
  { category: 'Digital Service Usage', value: '87.2%', trend: 'up' as const, change: '+4.5%' },
  { category: 'Public Transit Adoption', value: '42.3%', trend: 'up' as const, change: '+2.8%' },
  { category: 'Energy Consumption', value: '-3.2%', trend: 'down' as const, change: 'vs last year' },
  { category: 'Water Conservation', value: '+5.1%', trend: 'up' as const, change: 'vs target' },
  { category: 'Recycling Rate', value: '52.8%', trend: 'up' as const, change: '+3.4%' },
  { category: 'Community Reports', value: '1,284', trend: 'up' as const, change: '+12.3%' },
]

const BEHAVIOR_TRENDS = [
  { behavior: 'Smart Grid Adoption', pct: 34, color: 'bg-cyber-blue' },
  { behavior: 'EV Usage', pct: 18, color: 'bg-env-green' },
  { behavior: 'Carpooling', pct: 22, color: 'bg-transport-purple' },
  { behavior: 'Remote Work', pct: 48, color: 'bg-grid-gold' },
  { behavior: 'Digital Payments', pct: 92, color: 'bg-cyan-400' },
  { behavior: 'Telemedicine', pct: 38, color: 'bg-emergency-red' },
]

const SATISFACTION_DATA = [
  { service: 'Public Transport', satisfied: 72, neutral: 18, dissatisfied: 10 },
  { service: 'Waste Collection', satisfied: 81, neutral: 12, dissatisfied: 7 },
  { service: 'Parks & Recreation', satisfied: 88, neutral: 8, dissatisfied: 4 },
  { service: 'Internet Access', satisfied: 85, neutral: 10, dissatisfied: 5 },
  { service: 'Emergency Services', satisfied: 91, neutral: 6, dissatisfied: 3 },
]

export default function CitizenBehaviorPage() {
  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-4">
      <div className="mb-2">
        <h1 className="text-lg font-bold">Citizen Behavior</h1>
        <p className="text-xs text-gray-500 mt-0.5">Population behavior analysis, service adoption trends, and satisfaction metrics</p>
      </div>

      <motion.div variants={item} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
        <MetricTile value="87.2%" label="Digital Adoption" icon="📱" trend="up" trendValue="+4.5%" color="cyber" />
        <MetricTile value="52.8%" label="Recycling Rate" icon="♻️" trend="up" trendValue="+3.4%" color="green" />
        <MetricTile value="-3.2%" label="Energy Consumption" icon="⚡" trend="down" trendValue="vs LY" color="green" />
        <MetricTile value="81.2%" label="Avg Satisfaction" icon="😊" trend="up" color="gold" />
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Behavioral Metrics" subtitle="Key citizen behavior indicators" glow="cyber">
          <div className="space-y-2">
            {BEHAVIOR_METRICS.map((m) => (
              <div key={m.category} className="flex items-center justify-between py-1.5 border-b border-white/5 last:border-0">
                <span className="text-xs text-gray-300">{m.category}</span>
                <div className="flex items-center gap-2">
                  <span className="text-xs font-mono text-gray-200">{m.value}</span>
                  <span className={`text-[10px] ${m.trend === 'up' ? 'text-env-green' : 'text-emergency-red'}`}>
                    {m.trend === 'up' ? '↑' : '↓'} {m.change}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </GlassCard>

        <GlassCard title="Behavior Adoption Rates" subtitle="Citizen adoption of smart services" glow="green">
          <div className="space-y-2">
            {BEHAVIOR_TRENDS.map((b) => (
              <div key={b.behavior} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-gray-300">{b.behavior}</span>
                  <span className="text-gray-400">{b.pct}%</span>
                </div>
                <div className="h-2 bg-gray-800 rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${b.pct}%` }}
                    transition={{ duration: 1 }}
                    className={`h-full rounded-full ${b.color}`}
                  />
                </div>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Service Satisfaction Ratings" subtitle="Citizen satisfaction by service" glow="gold">
          <div className="space-y-3">
            {SATISFACTION_DATA.map((s) => (
              <div key={s.service} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-gray-300">{s.service}</span>
                  <span className="text-env-green">{s.satisfied}% satisfied</span>
                </div>
                <div className="flex h-2 rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${s.satisfied}%` }}
                    className="bg-env-green"
                  />
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${s.neutral}%` }}
                    className="bg-grid-gold/60"
                  />
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${s.dissatisfied}%` }}
                    className="bg-emergency-red/60"
                  />
                </div>
                <div className="flex items-center gap-3 text-[9px] text-gray-600">
                  <span className="flex items-center gap-1"><span className="w-1.5 h-1.5 rounded-full bg-env-green" /> {s.satisfied}%</span>
                  <span className="flex items-center gap-1"><span className="w-1.5 h-1.5 rounded-full bg-grid-gold/60" /> {s.neutral}%</span>
                  <span className="flex items-center gap-1"><span className="w-1.5 h-1.5 rounded-full bg-emergency-red/60" /> {s.dissatisfied}%</span>
                </div>
              </div>
            ))}
          </div>
        </GlassCard>

        <GlassCard title="Community Engagement" subtitle="Citizen participation metrics" glow="purple">
          <div className="grid grid-cols-2 gap-3">
            <div className="glass rounded-lg p-3 text-center">
              <p className="text-2xl font-bold font-mono text-cyber-blue">1,284</p>
              <p className="text-[10px] text-gray-500">Community Reports Today</p>
            </div>
            <div className="glass rounded-lg p-3 text-center">
              <p className="text-2xl font-bold font-mono text-env-green">847</p>
              <p className="text-[10px] text-gray-500">Suggestions Submitted</p>
            </div>
            <div className="glass rounded-lg p-3 text-center">
              <p className="text-2xl font-bold font-mono text-grid-gold">56%</p>
              <p className="text-[10px] text-gray-500">Civic Participation Rate</p>
            </div>
            <div className="glass rounded-lg p-3 text-center">
              <p className="text-2xl font-bold font-mono text-transport-purple">4.2</p>
              <p className="text-[10px] text-gray-500">Avg Response Rating</p>
            </div>
          </div>
        </GlassCard>
      </motion.div>
    </motion.div>
  )
}
