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

const POLICY_STATUS = [
  { name: 'Smart Grid Modernization Act', status: 'active' as const, progress: 78, impact: 'high' },
  { name: 'Water Conservation Initiative', status: 'active' as const, progress: 62, impact: 'medium' },
  { name: 'Traffic Decongestion Policy', status: 'pending' as const, progress: 34, impact: 'high' },
  { name: 'Renewable Energy Mandate 2030', status: 'active' as const, progress: 45, impact: 'critical' },
  { name: 'Public Safety Automation', status: 'draft' as const, progress: 15, impact: 'medium' },
]

const AUDIT_LOG = [
  { time: '14:22:01', action: 'Policy approved: Grid Modernization Phase 3', agent: 'Athena' },
  { time: '14:18:34', action: 'Budget allocation: $2.4M for water infrastructure', agent: 'Cortex' },
  { time: '14:12:10', action: 'Regulatory waiver granted for drone deliveries', agent: 'Harmony' },
  { time: '14:05:47', action: 'Emergency fund release: $500K for flood response', agent: 'Athena' },
  { time: '13:55:22', action: 'Traffic ordinance updated: Sector 7 speed limits', agent: 'Meridian' },
  { time: '13:42:05', action: 'Environmental compliance audit initiated', agent: 'Aether' },
  { time: '13:30:00', action: 'AI governance model v3.2 deployment approved', agent: 'Cortex' },
]

export default function GovernancePage() {
  const { governanceActions } = useCivicStore()

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-4">
      <div className="mb-2">
        <h1 className="text-lg font-bold">Autonomous Governance Console</h1>
        <p className="text-xs text-gray-500 mt-0.5">AI-assisted policy management, oversight, and automated governance</p>
      </div>

      <motion.div variants={item} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
        <MetricTile value="14" label="Active Policies" icon="⚖️" trend="up" trendValue="+2 this month" color="cyber" />
        <MetricTile value="1,542" label="AI Decisions Today" icon="🤖" trend="up" trendValue="+8.3%" color="gold" />
        <MetricTile value="98.2%" label="Compliance Rate" icon="✅" trend="up" color="green" />
        <MetricTile value="0" label="Policy Violations" icon="🛡️" trend="stable" color="green" />
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Policy Status Dashboard" subtitle="Active legislative initiatives" glow="cyber">
          <div className="space-y-2">
            {POLICY_STATUS.map((policy, i) => (
              <div key={policy.name} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <div className="flex items-center gap-2">
                    <span className="text-gray-300">{policy.name}</span>
                    <StatusBadge status={policy.status === 'active' ? 'online' : policy.status === 'pending' ? 'idle' : 'offline'} label={policy.status} size="sm" />
                  </div>
                  <span className={`text-[10px] ${policy.impact === 'critical' ? 'text-emergency-red' : policy.impact === 'high' ? 'text-grid-gold' : 'text-gray-500'}`}>
                    {policy.impact}
                  </span>
                </div>
                <div className="h-1.5 bg-gray-800 rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${policy.progress}%` }}
                    transition={{ duration: 1, delay: i * 0.1 }}
                    className="h-full rounded-full bg-cyber-blue"
                  />
                </div>
              </div>
            ))}
          </div>
        </GlassCard>

        <GlassCard title="Automated Decisions Feed" subtitle="Real-time AI governance actions" glow="gold">
          <div className="h-48 overflow-y-auto space-y-1">
            {AUDIT_LOG.map((entry, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.03 }}
                className="flex items-start gap-2 py-1 border-b border-white/5 last:border-0 text-xs"
              >
                <span className="text-gray-600 font-mono text-[10px] whitespace-nowrap">[{entry.time}]</span>
                <span className="text-gray-300 flex-1">{entry.action}</span>
                <span className="text-gray-500 text-[10px]">{entry.agent}</span>
              </motion.div>
            ))}
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <GlassCard title="Resource Allocation" subtitle="Budget and resource tracking" glow="gold">
          <div className="space-y-2">
            <div className="flex items-center justify-between text-xs">
              <span className="text-gray-400">Infrastructure Budget</span>
              <span className="text-cyber-blue font-mono">$12.4M / $15M</span>
            </div>
            <div className="h-1.5 bg-gray-800 rounded-full overflow-hidden">
              <motion.div initial={{ width: 0 }} animate={{ width: '83%' }} transition={{ duration: 1 }} className="h-full rounded-full bg-cyber-blue" />
            </div>
            <div className="flex items-center justify-between text-xs">
              <span className="text-gray-400">Emergency Fund</span>
              <span className="text-grid-gold font-mono">$2.1M / $5M</span>
            </div>
            <div className="h-1.5 bg-gray-800 rounded-full overflow-hidden">
              <motion.div initial={{ width: 0 }} animate={{ width: '42%' }} transition={{ duration: 1 }} className="h-full rounded-full bg-grid-gold" />
            </div>
            <div className="flex items-center justify-between text-xs">
              <span className="text-gray-400">R&D Allocation</span>
              <span className="text-env-green font-mono">$4.8M / $6M</span>
            </div>
            <div className="h-1.5 bg-gray-800 rounded-full overflow-hidden">
              <motion.div initial={{ width: 0 }} animate={{ width: '80%' }} transition={{ duration: 1 }} className="h-full rounded-full bg-env-green" />
            </div>
          </div>
        </GlassCard>

        <GlassCard title="Governance Metrics" subtitle="Key governance KPIs" glow="cyber">
          <div className="grid grid-cols-2 gap-3">
            <div className="text-center">
              <p className="text-2xl font-bold font-mono text-cyber-blue">142</p>
              <p className="text-[10px] text-gray-500">AI Executed Orders</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold font-mono text-grid-gold">12</p>
              <p className="text-[10px] text-gray-500">Pending Reviews</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold font-mono text-env-green">8</p>
              <p className="text-[10px] text-gray-500">Approved Today</p>
            </div>
            <div className="text-center">
              <p className="text-2xl font-bold font-mono text-emergency-red">0</p>
              <p className="text-[10px] text-gray-500">Rejected</p>
            </div>
          </div>
        </GlassCard>

        <GlassCard title="Approval Workflow" subtitle="Pending approvals" glow="gold">
          <div className="space-y-2">
            <div className="glass rounded-lg p-2 border border-grid-gold/20">
              <div className="flex items-center justify-between">
                <span className="text-xs text-gray-300">Traffic Policy Update</span>
                <StatusBadge status="idle" label="Pending" size="sm" />
              </div>
              <p className="text-[10px] text-gray-500 mt-1">Waiting: Council Review</p>
            </div>
            <div className="glass rounded-lg p-2 border border-cyber-blue/20">
              <div className="flex items-center justify-between">
                <span className="text-xs text-gray-300">Water Bond Issue</span>
                <StatusBadge status="online" label="Approved" size="sm" />
              </div>
              <p className="text-[10px] text-gray-500 mt-1">By: Athena (AI Governance)</p>
            </div>
            <div className="glass rounded-lg p-2 border border-grid-gold/20">
              <div className="flex items-center justify-between">
                <span className="text-xs text-gray-300">Emergency Protocol 7</span>
                <StatusBadge status="idle" label="Pending" size="sm" />
              </div>
              <p className="text-[10px] text-gray-500 mt-1">Waiting: Security Clearance</p>
            </div>
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item}>
        <GlassCard title="Audit Trail Viewer" subtitle="Complete governance action log" glow="cyber">
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-cyber-blue/20 text-gray-500">
                  <th className="text-left py-2 pr-4 font-medium">Timestamp</th>
                  <th className="text-left py-2 pr-4 font-medium">Action</th>
                  <th className="text-left py-2 pr-4 font-medium">Agent</th>
                  <th className="text-left py-2 font-medium">Status</th>
                </tr>
              </thead>
              <tbody>
                {AUDIT_LOG.slice(0, 5).map((entry, i) => (
                  <tr key={i} className="border-b border-white/5 hover:bg-white/5">
                    <td className="py-2 pr-4 text-gray-600 font-mono">{entry.time}</td>
                    <td className="py-2 pr-4 text-gray-300">{entry.action}</td>
                    <td className="py-2 pr-4 text-cyber-blue">{entry.agent}</td>
                    <td className="py-2"><StatusBadge status="online" size="sm" /></td>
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
