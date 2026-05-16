'use client'

import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/GlassCard'
import { MetricTile } from '@/components/ui/MetricTile'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { TrafficHeatmap } from '@/components/dashboard/TrafficHeatmap'
import { DataStream } from '@/components/ui/DataStream'
import { useCivicStore } from '@/stores/civicStore'

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.05 } },
}

const item = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0 },
}

const CONGESTION_HOTSPOTS = [
  { zone: 'I-95 / Downtown Exit', level: 'severe', delay: '18 min' },
  { zone: 'Main St / 5th Ave', level: 'high', delay: '12 min' },
  { zone: 'Highway 101 / Tech Corridor', level: 'high', delay: '9 min' },
  { zone: 'Waterfront Tunnel', level: 'moderate', delay: '6 min' },
  { zone: 'Airport Expressway', level: 'moderate', delay: '5 min' },
  { zone: 'University Ave', level: 'low', delay: '2 min' },
  { zone: 'Port Access Rd', level: 'severe', delay: '15 min' },
  { zone: 'Bridge 17 NB', level: 'high', delay: '10 min' },
]

const INTERSECTIONS = [
  { id: 'INT-01', name: 'Main & Broadway', status: 'online' as const, volume: 2847, speed: 38 },
  { id: 'INT-02', name: '5th & Pine', status: 'degraded' as const, volume: 3210, speed: 22 },
  { id: 'INT-03', name: 'Oak & Maple', status: 'online' as const, volume: 1850, speed: 45 },
  { id: 'INT-04', name: 'Airport Blvd', status: 'online' as const, volume: 4120, speed: 52 },
  { id: 'INT-05', name: 'Harbor Way', status: 'critical' as const, volume: 890, speed: 8 },
  { id: 'INT-06', name: 'Tech Parkway', status: 'online' as const, volume: 2650, speed: 41 },
]

const TRAFFIC_TRENDS = [
  { hour: '06:00', volume: 1200 },
  { hour: '07:00', volume: 3400 },
  { hour: '08:00', volume: 5800 },
  { hour: '09:00', volume: 4900 },
  { hour: '10:00', volume: 3800 },
  { hour: '11:00', volume: 3500 },
  { hour: '12:00', volume: 4200 },
  { hour: '13:00', volume: 3900 },
  { hour: '14:00', volume: 3700 },
  { hour: '15:00', volume: 4500 },
  { hour: '16:00', volume: 6100 },
  { hour: '17:00', volume: 7200 },
  { hour: '18:00', volume: 5500 },
  { hour: '19:00', volume: 3400 },
]

export default function TransportationPage() {
  const { transportMetrics } = useCivicStore()

  const avgSpeed = transportMetrics.reduce((sum, m) => sum + m.averageSpeed, 0) / transportMetrics.length
  const totalVolume = transportMetrics.reduce((sum, m) => sum + m.volume, 0)
  const severeZones = transportMetrics.filter((m) => m.congestion === 'severe').length

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-4">
      <div className="mb-2">
        <h1 className="text-lg font-bold">Transportation Cognition</h1>
        <p className="text-xs text-gray-500 mt-0.5">AI-powered traffic management and transit optimization</p>
      </div>

      <motion.div variants={item} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
        <MetricTile value={`${avgSpeed.toFixed(0)} km/h`} label="Avg Network Speed" icon="🚗" trend={avgSpeed > 35 ? 'up' : 'down'} color="purple" />
        <MetricTile value={totalVolume.toLocaleString()} label="Total Vehicle Volume" icon="🚦" trend="up" trendValue="+3.2% vs yesterday" color="gold" />
        <MetricTile value={severeZones} label="Severe Congestion Zones" icon="⚠️" trend={severeZones > 2 ? 'up' : 'down'} color="red" />
        <MetricTile value="82%" label="Transit On-Time Rate" icon="🚌" trend="up" trendValue="+1.5%" color="green" />
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Traffic Flow Map" subtitle="Real-time congestion overlay" glow="purple">
          <div className="relative w-full" style={{ paddingBottom: '60%' }}>
            <div className="absolute inset-0">
              <TrafficHeatmap />
            </div>
          </div>
        </GlassCard>

        <GlassCard title="Congestion Hotspots" subtitle="Areas requiring attention" glow="red">
          <div className="space-y-1">
            {CONGESTION_HOTSPOTS.map((spot, i) => (
              <motion.div
                key={spot.zone}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.05 }}
                className="flex items-center justify-between py-1.5 border-b border-white/5 last:border-0"
              >
                <div className="flex items-center gap-2">
                  <span className={`w-1.5 h-1.5 rounded-full ${spot.level === 'severe' ? 'bg-emergency-red' : spot.level === 'high' ? 'bg-orange-400' : spot.level === 'moderate' ? 'bg-grid-gold' : 'bg-env-green'}`} />
                  <span className="text-xs text-gray-300">{spot.zone}</span>
                </div>
                <div className="flex items-center gap-3">
                  <span className={`text-[10px] uppercase ${spot.level === 'severe' ? 'text-emergency-red' : spot.level === 'high' ? 'text-orange-400' : spot.level === 'moderate' ? 'text-grid-gold' : 'text-env-green'}`}>
                    {spot.level}
                  </span>
                  <span className="text-[10px] text-gray-500">{spot.delay}</span>
                </div>
              </motion.div>
            ))}
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Intersection Status" subtitle="Smart intersection monitoring" glow="cyber">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {INTERSECTIONS.map((isect) => (
              <div key={isect.id} className="glass rounded-lg p-2 border border-cyber-blue/10">
                <div className="flex items-center justify-between mb-1">
                  <span className="text-xs text-gray-300">{isect.name}</span>
                  <StatusBadge status={isect.status} size="sm" />
                </div>
                <div className="flex items-center justify-between text-[10px] text-gray-500">
                  <span>{isect.volume.toLocaleString()} veh</span>
                  <span>{isect.speed} km/h</span>
                </div>
              </div>
            ))}
          </div>
        </GlassCard>

        <GlassCard title="Traffic Volume Trend" subtitle="24-hour vehicle count by hour" glow="gold">
          <div className="h-40">
            <svg viewBox="0 0 420 160" width="100%" height="100%" className="overflow-visible">
              <defs>
                <linearGradient id="trafficGradient" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="rgba(153,51,255,0.3)" />
                  <stop offset="100%" stopColor="rgba(153,51,255,0)" />
                </linearGradient>
              </defs>
              {TRAFFIC_TRENDS.map((d, i) => {
                const x = 10 + i * (400 / TRAFFIC_TRENDS.length)
                const barH = (d.volume / 7500) * 130
                return (
                  <g key={d.hour}>
                    <rect x={x} y={140 - barH} width={12} height={barH} rx={2} fill="rgba(153,51,255,0.6)" />
                    {i % 2 === 0 && (
                      <text x={x + 6} y={155} textAnchor="middle" className="fill-gray-600 text-[6px]">{d.hour}</text>
                    )}
                  </g>
                )
              })}
            </svg>
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <GlassCard title="Emergency Routes" subtitle="Priority corridor status" glow="red">
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">Route E-1 (Hospital)</span>
              <StatusBadge status="online" label="Clear" size="sm" />
            </div>
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">Route E-2 (Fire Station 4)</span>
              <StatusBadge status="degraded" label="Moderate Traffic" size="sm" />
            </div>
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">Route E-3 (Airport)</span>
              <StatusBadge status="online" label="Clear" size="sm" />
            </div>
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">Route E-4 (Port)</span>
              <StatusBadge status="critical" label="Blocked" size="sm" />
            </div>
          </div>
        </GlassCard>

        <GlassCard title="Fleet Status" subtitle="Public transit & service fleet" glow="green">
          <div className="space-y-2">
            <div className="flex items-center justify-between text-xs">
              <span className="text-gray-400">Buses Active</span>
              <span className="text-env-green font-mono">342/400</span>
            </div>
            <div className="flex items-center justify-between text-xs">
              <span className="text-gray-400">Trains Active</span>
              <span className="text-cyber-blue font-mono">89/92</span>
            </div>
            <div className="flex items-center justify-between text-xs">
              <span className="text-gray-400">Emergency Fleet</span>
              <span className="text-grid-gold font-mono">156/180</span>
            </div>
            <div className="flex items-center justify-between text-xs">
              <span className="text-gray-400">Service Vehicles</span>
              <span className="text-transport-purple font-mono">203/240</span>
            </div>
          </div>
        </GlassCard>

        <GlassCard title="Transit Metrics" subtitle="Public transportation KPIs" glow="cyber">
          <div className="space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">On-Time Performance</span>
              <span className="text-sm font-mono text-env-green">82%</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">Avg Wait Time</span>
              <span className="text-sm font-mono text-grid-gold">8.4 min</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">Daily Ridership</span>
              <span className="text-sm font-mono text-cyber-blue">1.2M</span>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">Route Efficiency</span>
              <span className="text-sm font-mono text-transport-purple">87%</span>
            </div>
          </div>
        </GlassCard>
      </motion.div>
    </motion.div>
  )
}
