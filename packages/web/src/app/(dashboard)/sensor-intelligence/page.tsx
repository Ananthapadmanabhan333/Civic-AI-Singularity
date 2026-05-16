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

const SENSOR_TYPES = [
  { type: 'Environmental', total: 1280, online: 1245, offline: 35, coverage: '97.3%' },
  { type: 'Traffic', total: 840, online: 812, offline: 28, coverage: '96.7%' },
  { type: 'Infrastructure', total: 620, online: 598, offline: 22, coverage: '96.5%' },
  { type: 'Water Quality', total: 340, online: 332, offline: 8, coverage: '97.6%' },
  { type: 'Air Quality', total: 280, online: 275, offline: 5, coverage: '98.2%' },
  { type: 'Noise', total: 420, online: 408, offline: 12, coverage: '97.1%' },
]

const RECENT_READINGS = [
  { sensor: 'AQI-042', zone: 'Industrial', value: 142, unit: 'AQI', status: 'warning' as const },
  { sensor: 'TEMP-218', zone: 'Downtown', value: 24.5, unit: '°C', status: 'normal' as const },
  { sensor: 'FLOW-089', zone: 'Water Z-4', value: 3.2, unit: 'bar', status: 'critical' as const },
  { sensor: 'NOISE-156', zone: 'Airport', value: 78, unit: 'dB', status: 'warning' as const },
  { sensor: 'TRAF-312', zone: 'I-95', value: 2847, unit: 'veh/h', status: 'normal' as const },
]

export default function SensorIntelligencePage() {
  const totalSensors = SENSOR_TYPES.reduce((s, t) => s + t.total, 0)
  const totalOnline = SENSOR_TYPES.reduce((s, t) => s + t.online, 0)
  const uptime = ((totalOnline / totalSensors) * 100).toFixed(1)

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-4">
      <div className="mb-2">
        <h1 className="text-lg font-bold">Sensor Intelligence</h1>
        <p className="text-xs text-gray-500 mt-0.5">IoT sensor network monitoring and telemetry management</p>
      </div>

      <motion.div variants={item} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
        <MetricTile value={totalSensors.toLocaleString()} label="Total Sensors" icon="📡" trend="up" color="cyber" />
        <MetricTile value={totalOnline.toLocaleString()} label="Active Sensors" icon="✅" trend="up" color="green" />
        <MetricTile value={`${uptime}%`} label="Network Uptime" icon="📈" trend="up" color="green" />
        <MetricTile value={totalSensors - totalOnline} label="Offline Sensors" icon="⚠️" trend="down" color="red" />
      </motion.div>

      <motion.div variants={item}>
        <GlassCard title="Sensor Network Overview" subtitle="Coverage by category" glow="cyber">
          <div className="space-y-3">
            {SENSOR_TYPES.map((sensor) => (
              <div key={sensor.type} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <div className="flex items-center gap-2">
                    <span className="text-gray-300">{sensor.type}</span>
                    <StatusBadge status={parseFloat(sensor.coverage) >= 98 ? 'optimal' : parseFloat(sensor.coverage) >= 96 ? 'good' : 'fair'} size="sm" />
                  </div>
                  <div className="flex items-center gap-3 text-gray-500">
                    <span>{sensor.online}/{sensor.total}</span>
                    <span>{sensor.coverage} coverage</span>
                    {sensor.offline > 0 && <span className="text-emergency-red">{sensor.offline} offline</span>}
                  </div>
                </div>
                <div className="h-1.5 bg-gray-800 rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: sensor.coverage }}
                    transition={{ duration: 0.8 }}
                    className="h-full rounded-full bg-cyber-blue"
                  />
                </div>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item}>
        <GlassCard title="Recent Sensor Readings" subtitle="Latest telemetry samples" glow="cyber">
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-cyber-blue/20 text-gray-500">
                  <th className="text-left py-2 pr-4 font-medium">Sensor</th>
                  <th className="text-left py-2 pr-4 font-medium">Zone</th>
                  <th className="text-left py-2 pr-4 font-medium">Value</th>
                  <th className="text-left py-2 font-medium">Status</th>
                </tr>
              </thead>
              <tbody>
                {RECENT_READINGS.map((r, i) => (
                  <tr key={i} className="border-b border-white/5 hover:bg-white/5">
                    <td className="py-2 pr-4 text-cyber-blue font-mono">{r.sensor}</td>
                    <td className="py-2 pr-4 text-gray-400">{r.zone}</td>
                    <td className="py-2 pr-4 text-gray-300 font-mono">{r.value} {r.unit}</td>
                    <td className="py-2">
                      <StatusBadge status={r.status === 'normal' ? 'online' : r.status === 'warning' ? 'degraded' : 'critical'} label={r.status} size="sm" />
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </GlassCard>
      </motion.div>
    </motion.div>
  )
}
