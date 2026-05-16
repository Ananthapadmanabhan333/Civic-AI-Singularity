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

const ENV_ALERTS = [
  { time: '14:20', zone: 'Industrial Corridor', message: 'PM2.5 spike detected', severity: 'high' as const },
  { time: '14:05', zone: 'River Basin', message: 'Dissolved oxygen below threshold', severity: 'medium' as const },
  { time: '13:45', zone: 'Downtown Core', message: 'Noise levels exceed 75dB', severity: 'low' as const },
  { time: '13:20', zone: 'Greenbelt Zone 3', message: 'CO2 elevation detected', severity: 'medium' as const },
  { time: '12:50', zone: 'Waterfront', message: 'Water temperature anomaly', severity: 'low' as const },
]

const WEATHER_CONDITIONS = [
  { zone: 'Downtown', temp: 24, condition: 'Partly Cloudy', humidity: 52, wind: 14 },
  { zone: 'Suburbs', temp: 22, condition: 'Clear', humidity: 48, wind: 10 },
  { zone: 'Waterfront', temp: 20, condition: 'Foggy', humidity: 72, wind: 18 },
  { zone: 'Industrial', temp: 25, condition: 'Hazy', humidity: 45, wind: 8 },
]

const WATER_BODIES = [
  { name: 'River Delta', quality: 'good' as const, level: 4.2, temp: 18 },
  { name: 'Lake Central', quality: 'fair' as const, level: 3.8, temp: 20 },
  { name: 'Coastal Bay', quality: 'degraded' as const, level: 2.1, temp: 16 },
  { name: 'Reservoir', quality: 'optimal' as const, level: 5.6, temp: 17 },
]

const AQI_TREND = [82, 78, 85, 92, 88, 76, 71, 68, 73, 80, 75, 69]

export default function EnvironmentPage() {
  const { environmentMetrics } = useCivicStore()

  const avgAQI = Math.round(environmentMetrics.reduce((s, m) => s + m.aqi, 0) / environmentMetrics.length)
  const avgTemp = (environmentMetrics.reduce((s, m) => s + m.temperature, 0) / environmentMetrics.length).toFixed(1)
  const avgNoise = Math.round(environmentMetrics.reduce((s, m) => s + m.noiseLevel, 0) / environmentMetrics.length)

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-4">
      <div className="mb-2">
        <h1 className="text-lg font-bold">Environmental Intelligence</h1>
        <p className="text-xs text-gray-500 mt-0.5">Real-time environmental monitoring and climate analytics</p>
      </div>

      <motion.div variants={item} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
        <MetricTile value={avgAQI} label="Avg Air Quality Index" icon="🌍" trend={avgAQI < 80 ? 'up' : 'down'} color={avgAQI > 100 ? 'red' : avgAQI > 70 ? 'gold' : 'green'} />
        <MetricTile value={`${avgTemp}°C`} label="Avg Temperature" icon="🌡️" trend="stable" color="gold" />
        <MetricTile value={`${avgNoise} dB`} label="Avg Noise Level" icon="🔊" trend={avgNoise > 65 ? 'up' : 'down'} color={avgNoise > 70 ? 'red' : 'cyber'} />
        <MetricTile value="71%" label="Green Space Coverage" icon="🌿" trend="up" trendValue="+0.8%" color="green" />
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Air Quality Index by Zone" subtitle="Real-time AQI readings" glow="green">
          <div className="space-y-2">
            {environmentMetrics.slice(0, 6).map((m) => {
              const aqiColor = m.aqi <= 50 ? 'text-env-green' : m.aqi <= 100 ? 'text-grid-gold' : m.aqi <= 150 ? 'text-orange-400' : 'text-emergency-red'
              const aqiBg = m.aqi <= 50 ? 'bg-env-green/20' : m.aqi <= 100 ? 'bg-grid-gold/20' : m.aqi <= 150 ? 'bg-orange-400/20' : 'bg-emergency-red/20'
              const barPct = Math.min(100, (m.aqi / 250) * 100)
              return (
                <div key={m.zone} className="space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="text-gray-400">{m.zone}</span>
                    <span className={`font-mono font-bold ${aqiColor}`}>{m.aqi}</span>
                  </div>
                  <div className="h-1.5 bg-gray-800 rounded-full overflow-hidden">
                    <motion.div
                      initial={{ width: 0 }}
                      animate={{ width: `${barPct}%` }}
                      transition={{ duration: 1, delay: environmentMetrics.indexOf(m) * 0.1 }}
                      className={`h-full rounded-full ${aqiBg}`}
                    />
                  </div>
                </div>
              )
            })}
          </div>
          <div className="mt-3 flex items-center gap-3 text-[9px] text-gray-600">
            <span className="flex items-center gap-1"><span className="w-1.5 h-1.5 rounded-full bg-env-green" /> Good (0-50)</span>
            <span className="flex items-center gap-1"><span className="w-1.5 h-1.5 rounded-full bg-grid-gold" /> Moderate (51-100)</span>
            <span className="flex items-center gap-1"><span className="w-1.5 h-1.5 rounded-full bg-orange-400" /> Unhealthy (101-150)</span>
          </div>
        </GlassCard>

        <GlassCard title="Weather Conditions" subtitle="Zone-wise weather data" glow="cyber">
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
            {WEATHER_CONDITIONS.map((w) => (
              <div key={w.zone} className="glass rounded-lg p-2 border border-cyber-blue/10">
                <p className="text-xs text-gray-300">{w.zone}</p>
                <p className="text-lg font-mono text-cyber-blue">{w.temp}°C</p>
                <p className="text-[10px] text-gray-500">{w.condition}</p>
                <div className="flex items-center gap-2 mt-1 text-[9px] text-gray-600">
                  <span>💧 {w.humidity}%</span>
                  <span>💨 {w.wind} km/h</span>
                </div>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Water Body Status" subtitle="Quality and level monitoring" glow="cyan">
          <div className="space-y-2">
            {WATER_BODIES.map((wb) => {
              const statusMap = { optimal: 'online' as const, good: 'online' as const, fair: 'degraded' as const, degraded: 'critical' as const }
              return (
                <div key={wb.name} className="flex items-center justify-between py-1.5 border-b border-white/5 last:border-0">
                  <div>
                    <p className="text-xs text-gray-300">{wb.name}</p>
                    <div className="flex items-center gap-2 mt-0.5 text-[10px] text-gray-500">
                      <span>Level: {wb.level}m</span>
                      <span>Temp: {wb.temp}°C</span>
                    </div>
                  </div>
                  <StatusBadge status={statusMap[wb.quality]} label={wb.quality} size="sm" />
                </div>
              )
            })}
          </div>
        </GlassCard>

        <GlassCard title="AQI Trend (Last 12 Readings)" subtitle="Hourly average AQI progression" glow="green">
          <div className="h-32">
            <svg viewBox="0 0 340 120" width="100%" height="100%" className="overflow-visible">
              <defs>
                <linearGradient id="aqiGradient" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="rgba(0,255,136,0.3)" />
                  <stop offset="100%" stopColor="rgba(0,255,136,0)" />
                </linearGradient>
              </defs>
              <polyline
                points={AQI_TREND.map((v, i) => `${28 + i * 26},${95 - (v / 120) * 80}`).join(' ')}
                fill="none"
                stroke="#00ff88"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
              <polygon
                points={`${AQI_TREND.map((v, i) => `${28 + i * 26},${95 - (v / 120) * 80}`).join(' ')} ${28 + (AQI_TREND.length - 1) * 26},95 28,95`}
                fill="url(#aqiGradient)"
              />
              {AQI_TREND.map((v, i) => (
                <circle key={i} cx={28 + i * 26} cy={95 - (v / 120) * 80} r="2" fill="#00ff88" />
              ))}
            </svg>
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item}>
        <GlassCard title="Environmental Alerts Feed" subtitle="Active environmental notifications" glow="red">
          <div className="space-y-1">
            {ENV_ALERTS.map((alert, i) => (
              <div key={i} className="flex items-center gap-3 py-1.5 border-b border-white/5 last:border-0 text-xs">
                <span className="text-gray-600 font-mono text-[10px] w-12">{alert.time}</span>
                <span className={`w-1.5 h-1.5 rounded-full ${alert.severity === 'high' ? 'bg-emergency-red' : alert.severity === 'medium' ? 'bg-grid-gold' : 'bg-cyber-blue'}`} />
                <span className="text-gray-400 w-28">{alert.zone}</span>
                <span className="flex-1 text-gray-300">{alert.message}</span>
                <span className={`text-[9px] px-1.5 rounded ${alert.severity === 'high' ? 'bg-emergency-red/20 text-emergency-red' : alert.severity === 'medium' ? 'bg-grid-gold/20 text-grid-gold' : 'bg-cyber-blue/20 text-cyber-blue'}`}>
                  {alert.severity}
                </span>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>
    </motion.div>
  )
}
