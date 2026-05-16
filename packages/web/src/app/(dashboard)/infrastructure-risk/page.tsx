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

const RISK_ASSESSMENTS = [
  { sector: 'Energy Grid', risk: 'medium', probability: 34, impact: 'high', mitigation: 'Partial' },
  { sector: 'Water Systems', risk: 'low', probability: 18, impact: 'medium', mitigation: 'Sufficient' },
  { sector: 'Transportation', risk: 'high', probability: 62, impact: 'high', mitigation: 'In progress' },
  { sector: 'Healthcare', risk: 'medium', probability: 28, impact: 'critical', mitigation: 'Partial' },
  { sector: 'Communications', risk: 'low', probability: 12, impact: 'high', mitigation: 'Sufficient' },
  { sector: 'Waste Management', risk: 'medium', probability: 42, impact: 'medium', mitigation: 'Partial' },
]

const RISK_EVENTS = [
  { date: '2026-05-14', sector: 'Energy', event: 'Transformer failure risk detected', probability: 28, daysRemaining: 45 },
  { date: '2026-05-13', sector: 'Transport', event: 'Bridge structural fatigue indicator', probability: 52, daysRemaining: 90 },
  { date: '2026-05-12', sector: 'Water', event: 'Main line corrosion probability', probability: 18, daysRemaining: 180 },
  { date: '2026-05-11', sector: 'Comms', event: 'Backbone cable degradation', probability: 12, daysRemaining: 60 },
  { date: '2026-05-10', sector: 'Energy', event: 'Grid overload risk - peak season', probability: 68, daysRemaining: 30 },
]

const RISK_HISTORY = [42, 38, 45, 52, 48, 44, 40, 36, 38, 42, 46, 44]

export default function InfrastructureRiskPage() {
  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-4">
      <div className="mb-2">
        <h1 className="text-lg font-bold">Infrastructure Risk</h1>
        <p className="text-xs text-gray-500 mt-0.5">Risk assessment, predictive failure analysis, and mitigation tracking</p>
      </div>

      <motion.div variants={item} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
        <MetricTile value="Medium" label="Overall Risk Level" icon="⚠️" trend="down" trendValue="Improving" color="gold" />
        <MetricTile value="3" label="High Risk Sectors" icon="🔴" trend="stable" color="red" />
        <MetricTile value="34.2%" label="Avg Risk Probability" icon="📊" trend="down" trendValue="-2.1%" color="green" />
        <MetricTile value="12" label="Open Risks" icon="📋" trend="down" trendValue="-3" color="gold" />
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Risk Assessment Matrix" subtitle="Sector risk analysis" glow="red">
          <div className="space-y-2">
            {RISK_ASSESSMENTS.map((ra) => (
              <div key={ra.sector} className="flex items-center justify-between py-2 border-b border-white/5 last:border-0">
                <div className="flex-1">
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-gray-300">{ra.sector}</span>
                    <StatusBadge status={ra.risk === 'low' ? 'online' : ra.risk === 'medium' ? 'fair' : 'critical'} label={ra.risk} size="sm" />
                  </div>
                  <div className="flex items-center gap-2 mt-0.5">
                    <div className="flex-1 h-1 bg-gray-800 rounded-full overflow-hidden">
                      <motion.div
                        initial={{ width: 0 }}
                        animate={{ width: `${ra.probability}%` }}
                        transition={{ duration: 0.8 }}
                        className={`h-full rounded-full ${ra.probability >= 60 ? 'bg-emergency-red' : ra.probability >= 30 ? 'bg-grid-gold' : 'bg-env-green'}`}
                      />
                    </div>
                    <span className="text-[9px] text-gray-500 w-8">{ra.probability}%</span>
                  </div>
                </div>
                <div className="text-right text-[10px] ml-3">
                  <p className="text-gray-500">Impact: {ra.impact}</p>
                  <p className="text-gray-600">Mitigation: {ra.mitigation}</p>
                </div>
              </div>
            ))}
          </div>
        </GlassCard>

        <GlassCard title="Predicted Risk Events" subtitle="Upcoming failure probabilities" glow="gold">
          <div className="space-y-2">
            {RISK_EVENTS.map((evt, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.05 }}
                className="glass rounded-lg p-2 border border-cyber-blue/10"
              >
                <div className="flex items-center justify-between text-xs">
                  <div className="flex items-center gap-2">
                    <span className="text-cyber-blue font-medium">{evt.sector}</span>
                    <span className="text-gray-400">{evt.event}</span>
                  </div>
                  <span className={`font-mono ${evt.probability >= 50 ? 'text-emergency-red' : evt.probability >= 25 ? 'text-grid-gold' : 'text-env-green'}`}>
                    {evt.probability}%
                  </span>
                </div>
                <div className="flex items-center justify-between text-[10px] text-gray-500 mt-1">
                  <span>{evt.date}</span>
                  <span>{evt.daysRemaining} days to act</span>
                </div>
              </motion.div>
            ))}
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Risk Trend (12 months)" subtitle="Aggregate risk probability trend" glow="cyber">
          <div className="h-32">
            <svg viewBox="0 0 360 120" width="100%" height="100%">
              <defs>
                <linearGradient id="riskGrad" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="rgba(255,215,0,0.3)" />
                  <stop offset="100%" stopColor="rgba(255,215,0,0)" />
                </linearGradient>
              </defs>
              <polygon points={RISK_HISTORY.map((v, i) => `${15 + i * 30},${105 - (v / 60) * 90}`).join(' ')} fill="url(#riskGrad)" />
              <polyline points={RISK_HISTORY.map((v, i) => `${15 + i * 30},${105 - (v / 60) * 90}`).join(' ')} fill="none" stroke="#ffd700" strokeWidth="2" strokeLinecap="round" />
              {RISK_HISTORY.map((v, i) => (
                <circle key={i} cx={15 + i * 30} cy={105 - (v / 60) * 90} r="2.5" fill="#ffd700" />
              ))}
              {[0, 5, 11].map((i) => (
                <text key={i} x={15 + i * 30} y="118" textAnchor="middle" className="fill-gray-600 text-[6px]">
                  {['Jun','Jul','Aug','Sep','Oct','Nov','Dec','Jan','Feb','Mar','Apr','May'][i]}
                </text>
              ))}
            </svg>
          </div>
        </GlassCard>

        <GlassCard title="Risk by Category" subtitle="Probability distribution" glow="red">
          <div className="grid grid-cols-3 gap-2">
            {[
              { label: 'Structural', value: 38, color: 'bg-emergency-red' },
              { label: 'Mechanical', value: 28, color: 'bg-grid-gold' },
              { label: 'Cyber', value: 18, color: 'bg-cyber-blue' },
              { label: 'Natural', value: 44, color: 'bg-orange-400' },
              { label: 'Operational', value: 32, color: 'bg-transport-purple' },
              { label: 'Supply Chain', value: 24, color: 'bg-env-green' },
            ].map((cat) => (
              <div key={cat.label} className="text-center">
                <div className="text-lg font-mono text-gray-300">{cat.value}%</div>
                <div className="h-1 bg-gray-800 rounded-full mt-1 overflow-hidden">
                  <motion.div initial={{ width: 0 }} animate={{ width: `${cat.value}%` }} className={`h-full rounded-full ${cat.color}`} />
                </div>
                <p className="text-[9px] text-gray-500 mt-1">{cat.label}</p>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>
    </motion.div>
  )
}
