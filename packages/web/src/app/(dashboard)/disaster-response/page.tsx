'use client'

import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/GlassCard'
import { MetricTile } from '@/components/ui/MetricTile'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { useCivicStore } from '@/stores/civicStore'

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.05 } },
}

const item = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0 },
}

const AFFECTED_AREAS = [
  { zone: 'Sector 7 - Waterfront', affected: 45000, evacuated: 32000, damage: 'severe', status: 'responding' as const },
  { zone: 'Industrial Zone 4', affected: 12000, evacuated: 8900, damage: 'critical', status: 'active' as const },
  { zone: 'Residential Zone 12', affected: 8900, evacuated: 7800, damage: 'moderate', status: 'contained' as const },
  { zone: 'Commercial District B', affected: 3400, evacuated: 3400, damage: 'minor', status: 'resolved' as const },
]

const RESOURCES = [
  { type: 'Rescue Teams', total: 24, deployed: 18, available: 6 },
  { type: 'Medical Units', total: 45, deployed: 32, available: 13 },
  { type: 'Fire Units', total: 30, deployed: 22, available: 8 },
  { type: 'Helicopters', total: 8, deployed: 5, available: 3 },
  { type: 'Boats', total: 15, deployed: 10, available: 5 },
  { type: 'Drones', total: 40, deployed: 28, available: 12 },
]

const RECOVERY_PROGRESS = [
  { area: 'Sector 7 - Waterfront', progress: 35, phase: 'Response' },
  { area: 'Industrial Zone 4', progress: 15, phase: 'Active' },
  { area: 'Residential Zone 12', progress: 72, phase: 'Recovery' },
  { area: 'Commercial District B', progress: 95, phase: 'Restoration' },
]

export default function DisasterResponsePage() {
  const { emergencies } = useCivicStore()

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-4">
      <div className="mb-2">
        <h1 className="text-lg font-bold">Disaster Response Coordination</h1>
        <p className="text-xs text-gray-500 mt-0.5">Centralized emergency management and resource coordination</p>
      </div>

      <motion.div variants={item} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
        <MetricTile value={emergencies.length} label="Active Emergencies" icon="🚨" trend={emergencies.length > 1 ? 'up' : 'down'} color="red" />
        <MetricTile value="57,400" label="Affected Population" icon="👥" trend="up" color="red" />
        <MetricTile value="78%" label="Resource Deployment" icon="📦" trend="up" trendValue="+12%" color="gold" />
        <MetricTile value="$2.4M" label="Estimated Damage" icon="💰" trend="up" color="gold" />
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Active Emergency Map" subtitle="Geographic incident distribution" glow="red">
          <div className="relative w-full rounded-lg overflow-hidden" style={{ paddingBottom: '55%' }}>
            <div className="absolute inset-0 bg-gray-900">
              <div className="grid-bg w-full h-full opacity-50" />
              <div className="absolute top-1/4 left-1/3 w-16 h-16">
                <motion.div
                  animate={{ scale: [1, 1.2, 1] }}
                  transition={{ duration: 2, repeat: Infinity }}
                  className="w-full h-full rounded-full bg-emergency-red/30 border-2 border-emergency-red flex items-center justify-center"
                >
                  <span className="text-xs text-emergency-red">FIRE</span>
                </motion.div>
              </div>
              <div className="absolute top-1/2 left-1/2 w-20 h-20">
                <motion.div
                  animate={{ scale: [1, 1.15, 1] }}
                  transition={{ duration: 2.5, repeat: Infinity, delay: 0.5 }}
                  className="w-full h-full rounded-full bg-cyan-400/20 border-2 border-cyan-400 flex items-center justify-center"
                >
                  <span className="text-xs text-cyan-400">FLOOD</span>
                </motion.div>
              </div>
              <div className="absolute bottom-1 left-2 text-[9px] text-gray-600 font-mono">
                ▸ Lat: 40.7128N Lon: 74.0060W
              </div>
              <div className="absolute bottom-1 right-2 text-[9px] text-gray-600 font-mono">
                ZOOM: 8 | 4 INCIDENTS
              </div>
            </div>
          </div>
        </GlassCard>

        <GlassCard title="Emergency Timeline" subtitle="Critical event chronology" glow="red">
          <div className="space-y-2">
            {emergencies.map((em, i) => (
              <motion.div
                key={em.id}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.1 }}
                className="relative pl-4 pb-3 border-l border-emergency-red/30"
              >
                <div className="absolute left-[-4px] top-0 w-2 h-2 rounded-full bg-emergency-red" />
                <p className="text-xs text-gray-200">{em.type} — {em.location}</p>
                <p className="text-[10px] text-gray-500 mt-0.5">{em.description}</p>
                <div className="flex items-center gap-2 mt-1">
                  <StatusBadge status={em.status === 'active' ? 'critical' : em.status === 'responding' ? 'degraded' : em.status === 'contained' ? 'fair' : 'optimal'} label={em.status} size="sm" />
                  <span className="text-[9px] text-gray-600">{em.affectedPopulation.toLocaleString()} affected</span>
                </div>
              </motion.div>
            ))}
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Resource Deployment Status" subtitle="Available vs deployed resources" glow="gold">
          <div className="space-y-2">
            {RESOURCES.map((r) => (
              <div key={r.type} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-gray-400">{r.type}</span>
                  <span className="text-gray-500 font-mono">{r.deployed}/{r.total} <span className="text-gray-600">({r.available} avail)</span></span>
                </div>
                <div className="h-1.5 bg-gray-800 rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${(r.deployed / r.total) * 100}%` }}
                    transition={{ duration: 1 }}
                    className="h-full rounded-full bg-grid-gold"
                  />
                </div>
              </div>
            ))}
          </div>
        </GlassCard>

        <GlassCard title="Affected Area Statistics" subtitle="Impact assessment by zone" glow="red">
          <div className="space-y-2">
            {AFFECTED_AREAS.map((area, i) => (
              <div key={area.zone} className="glass rounded-lg p-2 border border-emergency-red/10">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-xs text-gray-300">{area.zone}</span>
                  <StatusBadge status={area.status === 'active' ? 'critical' : area.status === 'responding' ? 'degraded' : area.status === 'contained' ? 'fair' : 'optimal'} label={area.status} size="sm" />
                </div>
                <div className="grid grid-cols-3 gap-2 text-[10px] text-gray-500">
                  <span>Affected: {area.affected.toLocaleString()}</span>
                  <span>Evacuated: {area.evacuated.toLocaleString()}</span>
                  <span>Damage: {area.damage}</span>
                </div>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Predicted Path Visualization" subtitle="AI-projected disaster progression" glow="red">
          <div className="relative w-full" style={{ paddingBottom: '50%' }}>
            <div className="absolute inset-0 bg-gray-900 rounded-lg overflow-hidden">
              <svg viewBox="0 0 400 200" width="100%" height="100%">
                <defs>
                  <radialGradient id="floodGrad" cx="50%" cy="50%" r="50%">
                    <stop offset="0%" stopColor="rgba(0,200,255,0.3)" />
                    <stop offset="50%" stopColor="rgba(0,200,255,0.1)" />
                    <stop offset="100%" stopColor="rgba(0,200,255,0)" />
                  </radialGradient>
                  <marker id="arrowRed" markerWidth="8" markerHeight="6" refX="8" refY="3" orient="auto">
                    <path d="M0,0 L8,3 L0,6" fill="rgba(255,51,51,0.6)" />
                  </marker>
                </defs>
                <ellipse cx="200" cy="120" rx="80" ry="50" fill="url(#floodGrad)" />
                <motion.path
                  d="M 120 140 Q 160 100 200 120 T 280 110 T 340 130"
                  fill="none"
                  stroke="rgba(255,51,51,0.6)"
                  strokeWidth="2"
                  strokeDasharray="4 4"
                  markerEnd="url(#arrowRed)"
                  animate={{ strokeDashoffset: [0, -20] }}
                  transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
                />
                <text x="130" y="170" className="fill-gray-600 text-[8px]">Current</text>
                <text x="330" y="150" className="fill-emergency-red/60 text-[8px]">Predicted</text>
              </svg>
            </div>
          </div>
        </GlassCard>

        <GlassCard title="Recovery Progress" subtitle="Post-disaster recovery tracking" glow="green">
          <div className="space-y-3">
            {RECOVERY_PROGRESS.map((r) => (
              <div key={r.area} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-gray-400">{r.area}</span>
                  <span className="text-gray-500">{r.phase} — {r.progress}%</span>
                </div>
                <div className="h-2 bg-gray-800 rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${r.progress}%` }}
                    transition={{ duration: 1.5, ease: 'easeOut' }}
                    className={`h-full rounded-full ${r.progress >= 80 ? 'bg-env-green' : r.progress >= 50 ? 'bg-cyber-blue' : r.progress >= 25 ? 'bg-grid-gold' : 'bg-emergency-red'}`}
                  />
                </div>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>
    </motion.div>
  )
}
