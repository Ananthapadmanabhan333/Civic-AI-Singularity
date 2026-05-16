'use client'

import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/GlassCard'
import { MetricTile } from '@/components/ui/MetricTile'
import { ProgressRing } from '@/components/ui/ProgressRing'
import { useCivicStore } from '@/stores/civicStore'

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.05 } },
}

const item = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0 },
}

const AGENT_PERFORMANCE = [
  { name: 'Athena', tasks: 15420, accuracy: 97.2, latency: 12 },
  { name: 'Nexus', tasks: 28910, accuracy: 95.8, latency: 8 },
  { name: 'Aether', tasks: 12340, accuracy: 93.4, latency: 15 },
  { name: 'Meridian', tasks: 34210, accuracy: 96.1, latency: 6 },
  { name: 'Sentinel', tasks: 8930, accuracy: 98.7, latency: 4 },
  { name: 'Oculus', tasks: 45670, accuracy: 96.9, latency: 10 },
]

const TREND_DATA = [
  { month: 'Jan', infra: 76, env: 68, social: 72 },
  { month: 'Feb', infra: 78, env: 70, social: 74 },
  { month: 'Mar', infra: 80, env: 65, social: 75 },
  { month: 'Apr', infra: 77, env: 72, social: 73 },
  { month: 'May', infra: 82, env: 74, social: 76 },
  { month: 'Jun', infra: 84, env: 71, social: 78 },
]

const KPI_CARDS = [
  { label: 'Decision Accuracy', value: '96.8%', trend: 'up' as const, color: 'green' as const },
  { label: 'System Efficiency', value: '91.2%', trend: 'up' as const, color: 'cyber' as const },
  { label: 'Prediction Accuracy', value: '94.5%', trend: 'up' as const, color: 'purple' as const },
  { label: 'Response Time', value: '1.2s', trend: 'down' as const, color: 'gold' as const },
  { label: 'Data Throughput', value: '2.4 TB/d', trend: 'up' as const, color: 'green' as const },
  { label: 'False Positives', value: '0.02%', trend: 'down' as const, color: 'red' as const },
]

export default function AnalyticsPage() {
  const { societalHealth } = useCivicStore()

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-4">
      <div className="mb-2">
        <h1 className="text-lg font-bold">Analytics & Insights</h1>
        <p className="text-xs text-gray-500 mt-0.5">Deep data analysis, predictive modeling, and civic intelligence KPIs</p>
      </div>

      <motion.div variants={item} className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
        {KPI_CARDS.map((kpi) => (
          <MetricTile key={kpi.label} value={kpi.value} label={kpi.label} trend={kpi.trend} color={kpi.color} />
        ))}
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Societal Health Score Breakdown" subtitle="Composite index analysis" glow="cyber">
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-4">
            <ProgressRing value={societalHealth.education} size={80} color="cyber" label="Education" />
            <ProgressRing value={societalHealth.healthcare} size={80} color="red" label="Healthcare" />
            <ProgressRing value={societalHealth.safety} size={80} color="green" label="Safety" />
            <ProgressRing value={societalHealth.environment} size={80} color="gold" label="Environment" />
            <ProgressRing value={societalHealth.infrastructure} size={80} color="purple" label="Infrastructure" />
            <ProgressRing value={societalHealth.economy} size={80} color="gold" label="Economy" />
          </div>
        </GlassCard>

        <GlassCard title="Infrastructure Trend Analysis" subtitle="6-month performance trajectory" glow="cyber">
          <div className="h-48">
            <svg viewBox="0 0 400 180" width="100%" height="100%" className="overflow-visible">
              <defs>
                <linearGradient id="lineInfra" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="rgba(0,212,255,0.3)" />
                  <stop offset="100%" stopColor="rgba(0,212,255,0)" />
                </linearGradient>
                <linearGradient id="lineEnv" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="rgba(0,255,136,0.3)" />
                  <stop offset="100%" stopColor="rgba(0,255,136,0)" />
                </linearGradient>
              </defs>
              {TREND_DATA.map((d, i) => {
                const x = 40 + i * ((360) / (TREND_DATA.length - 1))
                return (
                  <g key={d.month}>
                    <text x={x} y="175" textAnchor="middle" className="fill-gray-600 text-[7px]">{d.month}</text>
                    <circle cx={x} cy={160 - d.infra * 1.5} r="2.5" fill="#00d4ff" />
                    <circle cx={x} cy={160 - d.env * 1.5} r="2.5" fill="#00ff88" />
                    <circle cx={x} cy={160 - d.social * 1.5} r="2.5" fill="#ffd700" />
                  </g>
                )
              })}
              <polyline points={TREND_DATA.map((d, i) => `${40 + i * (360 / (TREND_DATA.length - 1))},${160 - d.infra * 1.5}`).join(' ')} fill="none" stroke="#00d4ff" strokeWidth="2" />
              <polyline points={TREND_DATA.map((d, i) => `${40 + i * (360 / (TREND_DATA.length - 1))},${160 - d.env * 1.5}`).join(' ')} fill="none" stroke="#00ff88" strokeWidth="2" />
              <polyline points={TREND_DATA.map((d, i) => `${40 + i * (360 / (TREND_DATA.length - 1))},${160 - d.social * 1.5}`).join(' ')} fill="none" stroke="#ffd700" strokeWidth="2" />
              <text x="10" y="40" className="fill-cyber-blue text-[7px]">Infrastructure</text>
              <text x="10" y="55" className="fill-env-green text-[7px]">Environment</text>
              <text x="10" y="70" className="fill-grid-gold text-[7px]">Social</text>
            </svg>
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Predictive Risk Heatmap" subtitle="AI-projected risk zones" glow="red">
          <div className="relative w-full" style={{ paddingBottom: '50%' }}>
            <div className="absolute inset-0 bg-gray-900 rounded-lg overflow-hidden">
              <div className="grid grid-cols-8 grid-rows-6 gap-1 p-2 w-full h-full">
                {Array.from({ length: 48 }, (_, i) => {
                  const risk = Math.random()
                  return (
                    <div
                      key={i}
                      className="rounded-sm"
                      style={{
                        backgroundColor: risk > 0.7 ? 'rgba(255,51,51,0.6)' : risk > 0.4 ? 'rgba(255,215,0,0.4)' : 'rgba(0,212,255,0.2)',
                      }}
                    />
                  )
                })}
              </div>
              <div className="absolute bottom-1 left-2 text-[9px] text-gray-600">Grid: 8×6 risk sectors</div>
              <div className="absolute bottom-1 right-2 flex items-center gap-2 text-[8px]">
                <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-sm bg-cyber-blue/50" /> Low</span>
                <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-sm bg-grid-gold/50" /> Medium</span>
                <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-sm bg-emergency-red/60" /> High</span>
              </div>
            </div>
          </div>
        </GlassCard>

        <GlassCard title="Agent Performance Metrics" subtitle="AI agent efficiency comparison" glow="purple">
          <div className="space-y-2">
            {AGENT_PERFORMANCE.map((agent, i) => (
              <div key={agent.name} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <div className="flex items-center gap-2">
                    <span className="text-gray-300 w-16">{agent.name}</span>
                    <span className="text-[10px] text-gray-500">{agent.tasks.toLocaleString()} tasks</span>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="text-env-green text-[10px]">{agent.accuracy}%</span>
                    <span className="text-gray-500 text-[10px]">{agent.latency}ms</span>
                  </div>
                </div>
                <div className="h-1.5 bg-gray-800 rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${agent.accuracy}%` }}
                    transition={{ duration: 1, delay: i * 0.08 }}
                    className="h-full rounded-full bg-transport-purple"
                  />
                </div>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item}>
        <GlassCard title="Civic Intelligence KPIs" subtitle="Platform-wide performance indicators" glow="cyber">
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-5 gap-3">
            {[
              { label: 'Total Decisions', value: '247,890', change: '+12.4%' },
              { label: 'Avg Response', value: '1.2s', change: '-0.3s' },
              { label: 'System Uptime', value: '99.97%', change: '+0.02%' },
              { label: 'Data Processed', value: '2.4 TB', change: '+18%' },
              { label: 'Active Models', value: '42', change: '+3' },
            ].map((kpi) => (
              <div key={kpi.label} className="glass rounded-lg p-3 text-center border border-cyber-blue/10">
                <p className="text-sm font-bold font-mono text-cyber-blue">{kpi.value}</p>
                <p className="text-[9px] text-gray-500 mt-1">{kpi.label}</p>
                <p className="text-[9px] text-env-green mt-0.5">{kpi.change}</p>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>
    </motion.div>
  )
}
