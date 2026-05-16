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

const DEMOGRAPHICS = [
  { category: 'Population Served', value: '8.4M', trend: 'up' as const },
  { category: 'Median Age', value: '34.2', trend: 'stable' as const },
  { category: 'Employment Rate', value: '94.2%', trend: 'up' as const },
  { category: 'Education Index', value: '0.89', trend: 'up' as const },
  { category: 'Digital Access', value: '97.8%', trend: 'up' as const },
  { category: 'Quality of Life', value: '7.8/10', trend: 'up' as const },
]

const SOCIAL_TRENDS = [
  { metric: 'Community Engagement', value: 72, change: '+5.2%', direction: 'up' as const },
  { metric: 'Public Trust Index', value: 68, change: '+3.1%', direction: 'up' as const },
  { metric: 'Social Mobility', value: 61, change: '+1.8%', direction: 'up' as const },
  { metric: 'Digital Literacy', value: 84, change: '+7.4%', direction: 'up' as const },
  { metric: 'Volunteer Rate', value: 38, change: '-2.1%', direction: 'down' as const },
  { metric: 'Civic Participation', value: 56, change: '+4.5%', direction: 'up' as const },
]

const WELLBEING_DATA = [
  { zone: 'Downtown', score: 74, housing: 68, transport: 72, green: 65 },
  { zone: 'Suburbs', score: 82, housing: 78, transport: 80, green: 88 },
  { zone: 'Waterfront', score: 79, housing: 82, transport: 70, green: 76 },
  { zone: 'Industrial', score: 61, housing: 55, transport: 58, green: 42 },
  { zone: 'Tech Hub', score: 88, housing: 72, transport: 85, green: 70 },
]

export default function SocietalIntelligencePage() {
  const { societalHealth } = useCivicStore()

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-4">
      <div className="mb-2">
        <h1 className="text-lg font-bold">Societal Intelligence</h1>
        <p className="text-xs text-gray-500 mt-0.5">Population well-being analysis, social trends, and quality of life metrics</p>
      </div>

      <motion.div variants={item} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
        <MetricTile value="8.4M" label="Population Served" icon="👥" trend="up" color="cyber" />
        <MetricTile value={societalHealth.overall} label="Societal Health Score" icon="❤️" trend="up" color="green" />
        <MetricTile value="94.2%" label="Employment Rate" icon="💼" trend="up" color="green" />
        <MetricTile value="7.8/10" label="Quality of Life" icon="⭐" trend="up" color="gold" />
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Demographic Overview" subtitle="Key population metrics" glow="cyber">
          <div className="grid grid-cols-2 gap-3">
            {DEMOGRAPHICS.map((d) => (
              <div key={d.category} className="glass rounded-lg p-3 border border-cyber-blue/10">
                <p className="text-lg font-bold font-mono text-cyber-blue">{d.value}</p>
                <p className="text-[10px] text-gray-500">{d.category}</p>
                <span className={`text-[9px] ${d.trend === 'up' ? 'text-env-green' : 'text-gray-500'}`}>
                  {d.trend === 'up' ? '↑ Positive' : '→ Stable'}
                </span>
              </div>
            ))}
          </div>
        </GlassCard>

        <GlassCard title="Social Trend Indicators" subtitle="Year-over-year changes" glow="gold">
          <div className="space-y-2">
            {SOCIAL_TRENDS.map((st) => (
              <div key={st.metric} className="flex items-center justify-between py-1.5 border-b border-white/5 last:border-0">
                <span className="text-xs text-gray-300">{st.metric}</span>
                <div className="flex items-center gap-2">
                  <div className="w-20 h-1.5 bg-gray-800 rounded-full overflow-hidden">
                    <motion.div
                      initial={{ width: 0 }}
                      animate={{ width: `${st.value}%` }}
                      transition={{ duration: 0.8 }}
                      className={`h-full rounded-full ${st.value >= 70 ? 'bg-env-green' : st.value >= 50 ? 'bg-grid-gold' : 'bg-emergency-red'}`}
                    />
                  </div>
                  <span className="text-xs font-mono text-gray-400 w-8">{st.value}</span>
                  <span className={`text-[10px] ${st.direction === 'up' ? 'text-env-green' : 'text-emergency-red'}`}>
                    {st.change}
                  </span>
                </div>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item}>
        <GlassCard title="Zonal Well-being Index" subtitle="Quality of life by district" glow="green">
          <div className="space-y-3">
            {WELLBEING_DATA.map((zone) => (
              <div key={zone.zone} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-gray-300 font-medium">{zone.zone}</span>
                  <span className="text-env-green font-mono">{zone.score}/100</span>
                </div>
                <div className="flex items-center gap-3">
                  <div className="flex-1 h-1.5 bg-gray-800 rounded-full overflow-hidden">
                    <motion.div
                      initial={{ width: 0 }}
                      animate={{ width: `${zone.score}%` }}
                      transition={{ duration: 1 }}
                      className="h-full rounded-full bg-env-green"
                    />
                  </div>
                  <div className="flex items-center gap-2 text-[9px] text-gray-600">
                    <span>🏠 {zone.housing}</span>
                    <span>🚌 {zone.transport}</span>
                    <span>🌿 {zone.green}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>
    </motion.div>
  )
}
