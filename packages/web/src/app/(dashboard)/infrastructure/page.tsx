'use client'

import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/GlassCard'
import { MetricTile } from '@/components/ui/MetricTile'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { ProgressRing } from '@/components/ui/ProgressRing'
import { DataStream } from '@/components/ui/DataStream'
import { InfrastructureHealthChart } from '@/components/dashboard/InfrastructureHealthChart'
import { useCivicStore } from '@/stores/civicStore'

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.05 } },
}

const item = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0 },
}

export default function InfrastructurePage() {
  const { infrastructure } = useCivicStore()
  const energy = infrastructure.find((s) => s.id === 'energy')
  const water = infrastructure.find((s) => s.id === 'water')
  const transport = infrastructure.find((s) => s.id === 'transport')
  const healthcare = infrastructure.find((s) => s.id === 'healthcare')
  const comms = infrastructure.find((s) => s.id === 'communications')
  const waste = infrastructure.find((s) => s.id === 'waste')

  const anomalyFeed = [
    { time: '14:23:04', message: 'Sector 7 transformer temp elevated', severity: 'medium' as const },
    { time: '14:21:12', message: 'Water main pressure anomaly Z-4', severity: 'low' as const },
    { time: '14:18:55', message: 'Grid frequency deviation 0.15Hz', severity: 'high' as const },
    { time: '14:15:30', message: 'Comms node N-12 latency spike 45ms', severity: 'medium' as const },
    { time: '14:12:01', message: 'Healthcare wing B power fluctuation', severity: 'low' as const },
  ]

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-4">
      <div className="mb-2">
        <h1 className="text-lg font-bold">Infrastructure Intelligence</h1>
        <p className="text-xs text-gray-500 mt-0.5">Real-time national infrastructure monitoring and analysis</p>
      </div>

      <motion.div variants={item} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
        <MetricTile value={`${energy?.metrics.frequency ?? '—'} Hz`} label="Grid Frequency" icon="⚡" trend="stable" color="cyber" />
        <MetricTile value={`${energy?.metrics.voltage ?? '—'} V`} label="Grid Voltage" icon="🔌" trend="stable" color="cyber" />
        <MetricTile value={`${energy?.metrics.load ?? '—'}%`} label="Grid Load" icon="📊" trend={energy && energy.metrics.load > 75 ? 'up' : 'down'} color="gold" />
        <MetricTile value={`${energy?.metrics.renewable ?? '—'}%`} label="Renewable %" icon="🌱" trend="up" trendValue="target 40%" color="green" />
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <GlassCard title="Sector Health Overview" subtitle="Infrastructure performance by sector" glow="cyber">
          <InfrastructureHealthChart />
        </GlassCard>

        <GlassCard title="Water Distribution" subtitle="Zonal water metrics" glow="cyan">
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">System Pressure</span>
              <span className="text-sm font-mono text-cyan-400">{water?.metrics.pressure ?? '—'} bar</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">Flow Rate</span>
              <span className="text-sm font-mono text-cyan-400">{water?.metrics.flow ?? '—'} L/s</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">Water Quality</span>
              <span className="text-sm font-mono text-env-green">{water?.metrics.quality ?? '—'}%</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">Reservoir Level</span>
              <span className="text-sm font-mono text-cyber-blue">{water?.metrics.reservoir ?? '—'}%</span>
            </div>
            <ProgressRing value={water?.score ?? 0} size={60} color="green" />
          </div>
        </GlassCard>

        <GlassCard title="Waste Management" subtitle="Processing & recycling" glow="gold">
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">Collection Rate</span>
              <span className="text-sm font-mono text-grid-gold">{waste?.metrics.collection ?? '—'}%</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">Recycling Rate</span>
              <span className="text-sm font-mono text-env-green">{waste?.metrics.recycling ?? '—'}%</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">Processing Capacity</span>
              <span className="text-sm font-mono text-cyber-blue">{waste?.metrics.processing ?? '—'}%</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">Landfill Usage</span>
              <span className="text-sm font-mono text-orange-400">{waste?.metrics.landfill ?? '—'}%</span>
            </div>
            <ProgressRing value={waste?.score ?? 0} size={60} color="gold" />
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Healthcare Infrastructure" subtitle="Hospital load & capacity" glow="red">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <span className="metric-label">Bed Occupancy</span>
              <p className="text-lg font-mono text-emergency-red">{healthcare?.metrics.bedOccupancy ?? '—'}%</p>
            </div>
            <div>
              <span className="metric-label">ER Wait Time</span>
              <p className="text-lg font-mono text-grid-gold">{healthcare?.metrics.erWait ?? '—'} min</p>
            </div>
            <div>
              <span className="metric-label">Staff Available</span>
              <p className="text-lg font-mono text-env-green">{healthcare?.metrics.staffAvailable ?? '—'}%</p>
            </div>
            <div>
              <span className="metric-label">ICU Capacity</span>
              <p className="text-lg font-mono text-cyber-blue">{healthcare?.metrics.icuCapacity ?? '—'}%</p>
            </div>
          </div>
          <div className="mt-3">
            <StatusBadge status={healthcare?.health ?? 'good'} label={`Healthcare: ${healthcare?.health}`} size="md" />
          </div>
        </GlassCard>

        <GlassCard title="Anomaly Detection Feed" subtitle="Real-time infrastructure anomalies" glow="red">
          <DataStream lines={5} />
          <div className="mt-2 space-y-1">
            {anomalyFeed.map((a, i) => (
              <div key={i} className="flex items-center gap-2 text-[10px] font-mono py-0.5 border-b border-white/5">
                <span className="text-gray-600">[{a.time}]</span>
                <span className={`flex-1 truncate ${a.severity === 'high' ? 'text-emergency-red' : a.severity === 'medium' ? 'text-grid-gold' : 'text-gray-400'}`}>
                  {a.message}
                </span>
                <span className={`px-1 rounded text-[8px] ${a.severity === 'high' ? 'bg-emergency-red/20 text-emergency-red' : a.severity === 'medium' ? 'bg-grid-gold/20 text-grid-gold' : 'bg-gray-500/20 text-gray-400'}`}>
                  {a.severity}
                </span>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item}>
        <GlassCard title="Component Status Grid" subtitle="Infrastructure component health overview" glow="cyber">
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-6 gap-2">
            {infrastructure.map((sector) => (
              <div key={sector.id} className="glass rounded-lg p-2 text-center border border-cyber-blue/10">
                <StatusBadge status={sector.health} size="sm" />
                <p className="text-[10px] text-gray-400 mt-1">{sector.name}</p>
                <p className="text-xs font-mono text-gray-300">{sector.score}%</p>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>
    </motion.div>
  )
}
