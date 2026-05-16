'use client'

import { useState } from 'react'
import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/GlassCard'
import { MetricTile } from '@/components/ui/MetricTile'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { DigitalTwinViewport } from '@/components/dashboard/DigitalTwinViewport'

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.05 } },
}

const item = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0 },
}

const ENTITIES = [
  { id: 'E-001', type: 'Building', status: 'active' as const, zone: 'Downtown', data: 'Smart, 42 floors' },
  { id: 'E-002', type: 'Bridge', status: 'active' as const, zone: 'River Crossing', data: 'Load: 78%' },
  { id: 'E-003', type: 'Tunnel', status: 'degraded' as const, zone: 'Sector 7', data: 'Vent: 64%' },
  { id: 'E-004', type: 'Traffic Node', status: 'active' as const, zone: 'Intersection 12', data: 'Flow: 2,847 veh/h' },
  { id: 'E-005', type: 'Power Substation', status: 'active' as const, zone: 'Industrial', data: 'Load: 71%' },
  { id: 'E-006', type: 'Water Plant', status: 'critical' as const, zone: 'East Side', data: 'Press: 3.2 bar' },
  { id: 'E-007', type: 'Hospital', status: 'active' as const, zone: 'Medical District', data: 'Beds: 73%' },
  { id: 'E-008', type: 'School', status: 'active' as const, zone: 'Residential', data: 'Capacity: 62%' },
]

export default function DigitalTwinPage() {
  const [simSpeed, setSimSpeed] = useState(1)
  const [simPlaying, setSimPlaying] = useState(true)
  const [layers, setLayers] = useState({
    infrastructure: true,
    traffic: true,
    environment: true,
    population: false,
  })

  const toggleLayer = (key: keyof typeof layers) => {
    setLayers((prev) => ({ ...prev, [key]: !prev[key] }))
  }

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-4">
      <div className="mb-2">
        <h1 className="text-lg font-bold">Urban Digital Twin Visualization</h1>
        <p className="text-xs text-gray-500 mt-0.5">Real-time 3D city simulation with multi-layer intelligence</p>
      </div>

      <motion.div variants={item} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
        <MetricTile value="1,284" label="Active Entities" icon="🏙️" trend="up" color="cyber" />
        <MetricTile value="98.2%" label="Simulation Fidelity" icon="🎯" trend="stable" color="green" />
        <MetricTile value="360" label="Update Frequency" icon="🔄" trendValue="Hz" color="gold" />
        <MetricTile value={`${simSpeed}x`} label="Simulation Speed" icon="⏱️" trend="stable" color="purple" />
      </motion.div>

      <motion.div variants={item}>
        <GlassCard title="3D City Simulation Viewport" subtitle="Digital twin environment" glow="cyber" className="overflow-hidden">
          <div className="w-full" style={{ height: '420px' }}>
            <DigitalTwinViewport className="w-full h-full rounded-lg" />
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <GlassCard title="Simulation Controls" subtitle="Playback and speed" glow="cyber">
          <div className="space-y-3">
            <div className="flex items-center gap-3">
              <button
                onClick={() => setSimPlaying(!simPlaying)}
                className="px-4 py-2 rounded-lg bg-cyber-blue/10 border border-cyber-blue/30 text-cyber-blue text-xs hover:bg-cyber-blue/20 transition-colors"
              >
                {simPlaying ? '⏸ PAUSE' : '▶ PLAY'}
              </button>
              <button
                onClick={() => setSimSpeed(1)}
                className="px-3 py-2 rounded-lg bg-gray-800 border border-gray-700 text-gray-300 text-xs hover:bg-gray-700 transition-colors"
              >
                1x
              </button>
              <button
                onClick={() => setSimSpeed(2)}
                className="px-3 py-2 rounded-lg bg-gray-800 border border-gray-700 text-gray-300 text-xs hover:bg-gray-700 transition-colors"
              >
                2x
              </button>
              <button
                onClick={() => setSimSpeed(5)}
                className="px-3 py-2 rounded-lg bg-gray-800 border border-gray-700 text-gray-300 text-xs hover:bg-gray-700 transition-colors"
              >
                5x
              </button>
            </div>
            <div className="flex items-center gap-2 text-xs text-gray-500">
              <span className="w-2 h-2 rounded-full bg-env-green animate-pulse-dot" />
              {simPlaying ? `Simulating at ${simSpeed}x speed` : 'Simulation paused'}
            </div>
          </div>
        </GlassCard>

        <GlassCard title="Layer Toggles" subtitle="Data visualization layers" glow="green">
          <div className="space-y-2">
            {Object.entries(layers).map(([key, value]) => (
              <button
                key={key}
                onClick={() => toggleLayer(key as keyof typeof layers)}
                className="flex items-center justify-between w-full px-3 py-2 rounded-lg bg-gray-800/50 border border-cyber-blue/10 hover:bg-gray-800 transition-colors"
              >
                <span className="text-xs text-gray-300 capitalize">{key}</span>
                <div className={`w-8 h-4 rounded-full transition-colors ${value ? 'bg-cyber-blue' : 'bg-gray-700'} relative`}>
                  <div className={`w-3 h-3 rounded-full bg-white absolute top-0.5 transition-transform ${value ? 'translate-x-4' : 'translate-x-0.5'}`} />
                </div>
              </button>
            ))}
          </div>
        </GlassCard>

        <GlassCard title="Digital Twin Metrics" subtitle="Simulation performance data" glow="gold">
          <div className="grid grid-cols-2 gap-2">
            <div className="glass rounded-lg p-2 text-center">
              <p className="text-lg font-mono text-cyber-blue">1,284</p>
              <p className="text-[9px] text-gray-500">Entities Tracked</p>
            </div>
            <div className="glass rounded-lg p-2 text-center">
              <p className="text-lg font-mono text-env-green">360</p>
              <p className="text-[9px] text-gray-500">Updates/sec</p>
            </div>
            <div className="glass rounded-lg p-2 text-center">
              <p className="text-lg font-mono text-grid-gold">8</p>
              <p className="text-[9px] text-gray-500">Active Layers</p>
            </div>
            <div className="glass rounded-lg p-2 text-center">
              <p className="text-lg font-mono text-transport-purple">2.4GB</p>
              <p className="text-[9px] text-gray-500">Memory Used</p>
            </div>
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item}>
        <GlassCard title="Entity Status Grid" subtitle="Monitored digital twin entities" glow="cyber">
          <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-2">
            {ENTITIES.map((entity) => (
              <div key={entity.id} className="glass rounded-lg p-2 border border-cyber-blue/10">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-[10px] text-gray-600 font-mono">{entity.id}</span>
                  <StatusBadge status={entity.status} size="sm" />
                </div>
                <p className="text-xs text-gray-200">{entity.type}</p>
                <p className="text-[9px] text-gray-500">{entity.zone}</p>
                <p className="text-[9px] text-cyber-blue/70 mt-0.5">{entity.data}</p>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>
    </motion.div>
  )
}
