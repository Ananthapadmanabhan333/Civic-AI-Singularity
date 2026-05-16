'use client'

import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/GlassCard'
import { MetricTile } from '@/components/ui/MetricTile'
import { TrafficHeatmap } from '@/components/dashboard/TrafficHeatmap'
import { useCivicStore } from '@/stores/civicStore'

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.05 } },
}

const item = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0 },
}

const HOURLY_DATA = [
  { hour: '00', volume: 420 }, { hour: '02', volume: 180 }, { hour: '04', volume: 120 },
  { hour: '06', volume: 890 }, { hour: '08', volume: 5200 }, { hour: '10', volume: 3800 },
  { hour: '12', volume: 4100 }, { hour: '14', volume: 3600 }, { hour: '16', volume: 5800 },
  { hour: '18', volume: 7200 }, { hour: '20', volume: 4500 }, { hour: '22', volume: 2100 },
]

const CORRIDORS = [
  { name: 'I-95 Northbound', congestion: 87, speed: 24, trend: 'up' as const },
  { name: 'I-95 Southbound', congestion: 72, speed: 35, trend: 'up' as const },
  { name: 'Highway 101', congestion: 65, speed: 42, trend: 'stable' as const },
  { name: 'Downtown Loop', congestion: 91, speed: 18, trend: 'up' as const },
  { name: 'Airport Express', congestion: 58, speed: 48, trend: 'down' as const },
  { name: 'Waterfront Drive', congestion: 45, speed: 52, trend: 'stable' as const },
]

export default function TrafficHeatmapsPage() {
  const { transportMetrics } = useCivicStore()

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-4">
      <div className="mb-2">
        <h1 className="text-lg font-bold">Traffic Heatmaps</h1>
        <p className="text-xs text-gray-500 mt-0.5">Real-time congestion visualization and traffic flow analysis</p>
      </div>

      <motion.div variants={item} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
        <MetricTile value="58.2" label="Avg Congestion %" icon="🚦" trend="up" color="gold" />
        <MetricTile value="12" label="Zones Monitored" icon="🗺️" trend="stable" color="cyber" />
        <MetricTile value="34.8K" label="Peak Hour Volume" icon="🚗" trend="up" color="red" />
        <MetricTile value="42 km/h" label="Avg Network Speed" icon="📊" trend="down" color="purple" />
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Live Congestion Map" subtitle="Real-time heatmap overlay" glow="red">
          <TrafficHeatmap />
        </GlassCard>

        <GlassCard title="Major Corridor Status" subtitle="Key route congestion levels" glow="gold">
          <div className="space-y-2">
            {CORRIDORS.map((cor) => (
              <div key={cor.name} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-gray-300">{cor.name}</span>
                  <div className="flex items-center gap-2">
                    <span className={cor.congestion >= 80 ? 'text-emergency-red' : cor.congestion >= 60 ? 'text-grid-gold' : 'text-env-green'}>
                      {cor.congestion}%
                    </span>
                    <span className="text-gray-500">{cor.speed} km/h</span>
                    <span className={cor.trend === 'up' ? 'text-emergency-red' : cor.trend === 'down' ? 'text-env-green' : 'text-gray-500'}>
                      {cor.trend === 'up' ? '↑' : cor.trend === 'down' ? '↓' : '→'}
                    </span>
                  </div>
                </div>
                <div className="h-1.5 bg-gray-800 rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${cor.congestion}%` }}
                    transition={{ duration: 1 }}
                    className={`h-full rounded-full ${cor.congestion >= 80 ? 'bg-emergency-red' : cor.congestion >= 60 ? 'bg-grid-gold' : 'bg-env-green'}`}
                  />
                </div>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="24-Hour Traffic Volume" subtitle="Hourly vehicle count" glow="cyber">
          <div className="h-36">
            <svg viewBox="0 0 360 130" width="100%" height="100%">
              <defs>
                <linearGradient id="volGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="rgba(0,212,255,0.4)" />
                  <stop offset="100%" stopColor="rgba(0,212,255,0)" />
                </linearGradient>
              </defs>
              <polygon points={HOURLY_DATA.map((d, i) => `${15 + i * 30},${120 - (d.volume / 7500) * 100}`).join(' ')} fill="url(#volGrad)" />
              <polyline points={HOURLY_DATA.map((d, i) => `${15 + i * 30},${120 - (d.volume / 7500) * 100}`).join(' ')} fill="none" stroke="#00d4ff" strokeWidth="1.5" strokeLinecap="round" />
              {HOURLY_DATA.filter((_, i) => i % 2 === 0).map((d, i) => (
                <text key={d.hour} x={15 + (i * 2) * 30} y="128" textAnchor="middle" className="fill-gray-600 text-[6px]">{d.hour}</text>
              ))}
            </svg>
          </div>
        </GlassCard>

        <GlassCard title="Zone Comparison" subtitle="Congestion by district" glow="purple">
          <div className="space-y-2">
            {transportMetrics.slice(0, 6).map((m) => (
              <div key={m.intersectionId} className="flex items-center justify-between py-1 border-b border-white/5 text-xs">
                <span className="text-gray-400">{m.zone}</span>
                <div className="flex items-center gap-3">
                  <span className={`${m.congestion === 'severe' ? 'text-emergency-red' : m.congestion === 'high' ? 'text-orange-400' : m.congestion === 'moderate' ? 'text-grid-gold' : 'text-env-green'}`}>
                    {m.congestion}
                  </span>
                  <span className="text-gray-500">{m.averageSpeed.toFixed(0)} km/h</span>
                  <span className="text-gray-600">{m.volume.toLocaleString()}</span>
                </div>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>
    </motion.div>
  )
}
