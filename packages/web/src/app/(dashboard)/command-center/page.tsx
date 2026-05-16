'use client'

import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/GlassCard'
import { MetricTile } from '@/components/ui/MetricTile'
import { SystemStatusBar } from '@/components/dashboard/SystemStatusBar'
import { SocietalHealthGauge } from '@/components/dashboard/SocietalHealthGauge'
import { AlertFeed } from '@/components/dashboard/AlertFeed'
import { TelemetryTicker } from '@/components/dashboard/TelemetryTicker'
import { InfrastructureHealthChart } from '@/components/dashboard/InfrastructureHealthChart'
import { AgentStatusGrid } from '@/components/dashboard/AgentStatusGrid'
import { NetworkGraph } from '@/components/ui/NetworkGraph'
import { DataStream } from '@/components/ui/DataStream'
import { useCivicStore } from '@/stores/civicStore'
import { useTelemetry } from '@/hooks/useTelemetry'
import { useRealtime } from '@/hooks/useRealtime'

const container = {
  hidden: { opacity: 0 },
  show: {
    opacity: 1,
    transition: { staggerChildren: 0.06 },
  },
}

const item = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0 },
}

export default function CommandCenterPage() {
  const { societalHealth, alerts, agents, acknowledgeAlert } = useCivicStore()
  const telemetry = useTelemetry()
  useRealtime()

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-4">
      <div className="flex items-center justify-between mb-2">
        <div>
          <h1 className="text-lg font-bold text-gray-100 tracking-tight">Command Center</h1>
          <p className="text-xs text-gray-500 mt-0.5">National Infrastructure Intelligence Platform — Real-time Overview</p>
        </div>
      </div>

      <motion.div variants={item}>
        <SystemStatusBar />
      </motion.div>

      <motion.div variants={item}>
        <TelemetryTicker className="glass rounded-lg p-2" />
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
        <MetricTile value={telemetry.gridFrequency.toFixed(2)} label="Grid Frequency" icon="⚡" trend="stable" color="cyber" unit="Hz" />
        <MetricTile value={`${telemetry.gridLoad.toFixed(1)}%`} label="Grid Load" icon="📊" trend={telemetry.gridLoad > 70 ? 'up' : 'down'} trendValue="vs target" color="gold" />
        <MetricTile value={`${telemetry.renewablePercent.toFixed(1)}%`} label="Renewable Energy" icon="🌱" trend="up" trendValue="+2.1%" color="green" />
        <MetricTile value={telemetry.airQualityIndex} label="Air Quality Index" icon="🌍" trend={telemetry.airQualityIndex > 100 ? 'down' : 'up'} color={telemetry.airQualityIndex > 100 ? 'red' : 'cyber'} />
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <GlassCard title="Societal Health Score" subtitle="Composite civilization metric" glow="cyber" className="lg:col-span-1">
          <SocietalHealthGauge value={societalHealth.overall} />
        </GlassCard>

        <GlassCard title="Infrastructure Map" subtitle="Network topology" glow="cyber" className="lg:col-span-1">
          <NetworkGraph />
        </GlassCard>

        <GlassCard title="Infrastructure Health" subtitle="Sector performance" glow="green" className="lg:col-span-1">
          <InfrastructureHealthChart />
        </GlassCard>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Active Alerts" subtitle={`${alerts.filter((a) => !a.acknowledged).length} unacknowledged`} glow="red">
          <AlertFeed
            alerts={alerts.slice(0, 8)}
            maxHeight="320px"
            onDismiss={acknowledgeAlert}
          />
        </GlassCard>

        <GlassCard title="AI Agent Activity" subtitle="14 agents online" glow="purple">
          <AgentStatusGrid agents={agents} limit={6} />
          <div className="mt-3">
            <DataStream lines={4} />
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 md:grid-cols-4 gap-3">
        <MetricTile value={`${telemetry.waterPressure.toFixed(2)} bar`} label="Water Pressure" icon="💧" trend="stable" color="cyber" />
        <MetricTile value={`${telemetry.waterFlow.toFixed(0)} L/s`} label="Water Flow" icon="🌊" trend={telemetry.waterFlow > 320 ? 'up' : 'down'} color="cyber" />
        <MetricTile value={`${telemetry.avgTrafficSpeed.toFixed(0)} km/h`} label="Avg Traffic Speed" icon="🚗" trend={telemetry.avgTrafficSpeed > 40 ? 'up' : 'down'} color="purple" />
        <MetricTile value={`${telemetry.congestionIndex.toFixed(0)}%`} label="Congestion Index" icon="🚦" trend={telemetry.congestionIndex > 50 ? 'up' : 'down'} trendValue="city-wide" color="gold" />
      </motion.div>
    </motion.div>
  )
}
