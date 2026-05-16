'use client'

import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/GlassCard'
import { MetricTile } from '@/components/ui/MetricTile'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { ProgressRing } from '@/components/ui/ProgressRing'
import { DataStream } from '@/components/ui/DataStream'
import { useCivicStore } from '@/stores/civicStore'

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.04 } },
}

const item = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0 },
}

const COMMUNICATION_LOG = [
  { from: 'Nexus', to: 'Meridian', msg: 'Traffic reroute request for Sector 7', time: 'just now' },
  { from: 'Aether', to: 'Athena', msg: 'AQI spike detected; recommending curfew', time: '30s ago' },
  { from: 'Sentinel', to: 'Pulse', msg: 'Perimeter scan complete - 0 threats', time: '1m ago' },
  { from: 'Meridian', to: 'Nexus', msg: 'Route optimization complete - 12% improvement', time: '2m ago' },
  { from: 'Oculus', to: 'Cortex', msg: 'Predictive model v3.2 validation passed', time: '3m ago' },
  { from: 'Athena', to: 'Harmony', msg: 'Policy impact analysis requested', time: '4m ago' },
  { from: 'Terra', to: 'Nexus', msg: 'Water pressure anomaly isolated to Z-4', time: '5m ago' },
]

const CAPABILITY_MATRIX = [
  { name: 'Athena', governance: 98, analysis: 92, decision: 95, communication: 90 },
  { name: 'Nexus', governance: 78, analysis: 95, decision: 92, communication: 85 },
  { name: 'Aether', governance: 82, analysis: 96, decision: 88, communication: 80 },
  { name: 'Meridian', governance: 75, analysis: 90, decision: 94, communication: 88 },
  { name: 'Sentinel', governance: 88, analysis: 94, decision: 97, communication: 82 },
  { name: 'Oculus', governance: 85, analysis: 99, decision: 93, communication: 78 },
  { name: 'Cortex', governance: 96, analysis: 93, decision: 94, communication: 86 },
]

export default function AgentsPage() {
  const { agents } = useCivicStore()

  const totalDecisions = agents.reduce((sum, a) => sum + a.decisions, 0)
  const avgConfidence = agents.reduce((sum, a) => sum + a.confidence, 0) / agents.length
  const activeAgents = agents.filter((a) => a.status === 'active').length

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-4">
      <div className="mb-2">
        <h1 className="text-lg font-bold">AI Agent Collaboration Center</h1>
        <p className="text-xs text-gray-500 mt-0.5">Multi-agent collective intelligence coordination and monitoring</p>
      </div>

      <motion.div variants={item} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
        <MetricTile value={`${activeAgents}/${agents.length}`} label="Agents Online" icon="🤖" trend="up" color="green" />
        <MetricTile value={totalDecisions.toLocaleString()} label="Total Decisions" icon="🧠" trend="up" trendValue="+8.3% today" color="cyber" />
        <MetricTile value={`${avgConfidence.toFixed(1)}%`} label="Avg Confidence" icon="🎯" trend="up" color="green" />
        <MetricTile value="98.2%" label="Task Success Rate" icon="✅" trend="up" color="purple" />
      </motion.div>

      <motion.div variants={item}>
        <GlassCard title="Agent Status Grid" subtitle="All 14 AI agents and their current state" glow="cyber">
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-2">
            {agents.map((agent, i) => (
              <motion.div
                key={agent.id}
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: i * 0.03 }}
                className="glass rounded-lg p-3 border border-cyber-blue/10 hover:border-cyber-blue/30 transition-all"
              >
                <div className="flex items-center justify-between mb-1">
                  <span className="text-sm font-semibold text-gray-200">{agent.name}</span>
                  <StatusBadge status={agent.status} size="sm" />
                </div>
                <p className="text-[10px] text-gray-500 capitalize mb-2">{agent.category}</p>
                <div className="space-y-1">
                  <div className="flex items-center justify-between text-[10px]">
                    <span className="text-gray-500">Confidence</span>
                    <span className="text-cyber-blue">{agent.confidence}%</span>
                  </div>
                  <div className="h-1 bg-gray-800 rounded-full overflow-hidden">
                    <div className="h-full rounded-full bg-cyber-blue" style={{ width: `${agent.confidence}%` }} />
                  </div>
                  <div className="flex items-center justify-between text-[10px]">
                    <span className="text-gray-500">Decisions</span>
                    <span className="text-gray-400">{agent.decisions.toLocaleString()}</span>
                  </div>
                  <div className="flex items-center justify-between text-[10px]">
                    <span className="text-gray-500">Memory</span>
                    <span className="text-gray-400">{agent.memoryUsage}%</span>
                  </div>
                  <div className="flex flex-wrap gap-1 mt-1">
                    {agent.tasks.map((task) => (
                      <span key={task} className="text-[8px] bg-gray-800 text-gray-500 px-1 rounded">{task}</span>
                    ))}
                  </div>
                </div>
              </motion.div>
            ))}
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Agent Communication Stream" subtitle="Inter-agent message exchange" glow="purple">
          <div className="h-48 overflow-y-auto space-y-1">
            {COMMUNICATION_LOG.map((msg, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.03 }}
                className="flex items-start gap-2 py-1 border-b border-white/5 last:border-0 text-xs"
              >
                <span className="text-gray-600 font-mono text-[10px] w-12">{msg.time}</span>
                <span className="text-cyber-blue font-medium">{msg.from}</span>
                <span className="text-gray-600">→</span>
                <span className="text-transport-purple font-medium">{msg.to}</span>
                <span className="text-gray-300 flex-1 truncate">{msg.msg}</span>
              </motion.div>
            ))}
          </div>
        </GlassCard>

        <GlassCard title="Collective Intelligence Metrics" subtitle="Swarm intelligence KPIs" glow="gold">
          <div className="grid grid-cols-2 gap-3">
            <div className="glass rounded-lg p-3 text-center">
              <p className="text-2xl font-bold font-mono text-cyber-blue">142K</p>
              <p className="text-[9px] text-gray-500">Collective Decisions/hr</p>
            </div>
            <div className="glass rounded-lg p-3 text-center">
              <p className="text-2xl font-bold font-mono text-env-green">94.7%</p>
              <p className="text-[9px] text-gray-500">Consensus Accuracy</p>
            </div>
            <div className="glass rounded-lg p-3 text-center">
              <p className="text-2xl font-bold font-mono text-grid-gold">1.2s</p>
              <p className="text-[9px] text-gray-500">Avg Negotiation Time</p>
            </div>
            <div className="glass rounded-lg p-3 text-center">
              <p className="text-2xl font-bold font-mono text-transport-purple">98%</p>
              <p className="text-[9px] text-gray-500">Task Distribution</p>
            </div>
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <GlassCard title="Capability Matrix" subtitle="Agent skill proficiency" glow="cyber">
          <div className="space-y-2">
            {CAPABILITY_MATRIX.map((agent) => (
              <div key={agent.name} className="space-y-1">
                <span className="text-xs text-gray-300 font-medium">{agent.name}</span>
                <div className="grid grid-cols-4 gap-1">
                  <div className="h-1 bg-gray-800 rounded-full overflow-hidden">
                    <motion.div initial={{ width: 0 }} animate={{ width: `${agent.governance}%` }} className="h-full rounded-full bg-grid-gold" />
                  </div>
                  <div className="h-1 bg-gray-800 rounded-full overflow-hidden">
                    <motion.div initial={{ width: 0 }} animate={{ width: `${agent.analysis}%` }} className="h-full rounded-full bg-cyber-blue" />
                  </div>
                  <div className="h-1 bg-gray-800 rounded-full overflow-hidden">
                    <motion.div initial={{ width: 0 }} animate={{ width: `${agent.decision}%` }} className="h-full rounded-full bg-env-green" />
                  </div>
                  <div className="h-1 bg-gray-800 rounded-full overflow-hidden">
                    <motion.div initial={{ width: 0 }} animate={{ width: `${agent.communication}%` }} className="h-full rounded-full bg-transport-purple" />
                  </div>
                </div>
              </div>
            ))}
          </div>
          <div className="flex items-center gap-3 mt-2 text-[9px] text-gray-600">
            <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-grid-gold" /> Gov</span>
            <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-cyber-blue" /> Analysis</span>
            <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-env-green" /> Decision</span>
            <span className="flex items-center gap-1"><span className="w-2 h-2 rounded-full bg-transport-purple" /> Comm</span>
          </div>
        </GlassCard>

        <GlassCard title="Task Assignments" subtitle="Current agent workloads" glow="green">
          <div className="space-y-2">
            {agents.slice(0, 8).map((agent) => (
              <div key={agent.id} className="flex items-center justify-between py-1 border-b border-white/5 last:border-0">
                <div className="flex items-center gap-2">
                  <StatusBadge status={agent.status} size="sm" />
                  <span className="text-xs text-gray-300">{agent.name}</span>
                </div>
                <div className="flex items-center gap-2">
                  <span className="text-[10px] text-gray-500">{agent.tasks.length} tasks</span>
                  <span className="text-[10px] text-gray-600 font-mono">{agent.memoryUsage}%</span>
                </div>
              </div>
            ))}
          </div>
        </GlassCard>

        <GlassCard title="Memory Utilization" subtitle="Agent memory allocation stats" glow="purple">
          <div className="space-y-2">
            {agents.slice(0, 8).map((agent) => (
              <div key={agent.id} className="space-y-1">
                <div className="flex items-center justify-between text-xs">
                  <span className="text-gray-400">{agent.name}</span>
                  <span className="text-gray-500">{agent.memoryUsage}%</span>
                </div>
                <div className="h-1 bg-gray-800 rounded-full overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${agent.memoryUsage}%` }}
                    transition={{ duration: 1 }}
                    className={`h-full rounded-full ${agent.memoryUsage > 80 ? 'bg-emergency-red' : agent.memoryUsage > 60 ? 'bg-grid-gold' : 'bg-cyber-blue'}`}
                  />
                </div>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item}>
        <GlassCard title="Negotiation Status" subtitle="Active inter-agent negotiations" glow="gold">
          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-2">
            {[
              { between: 'Nexus ↔ Meridian', topic: 'Traffic reroute priority', status: 'in-progress' as const, eta: '30s' },
              { between: 'Athena ↔ Cortex', topic: 'Policy resource allocation', status: 'resolved' as const, eta: '—' },
              { between: 'Aether ↔ Terra', topic: 'Environmental mitigation plan', status: 'in-progress' as const, eta: '2m' },
              { between: 'Sentinel ↔ Pulse', topic: 'Security protocol update', status: 'pending' as const, eta: '5m' },
              { between: 'Oculus ↔ Lumen', topic: 'Report generation schedule', status: 'resolved' as const, eta: '—' },
              { between: 'Meridian ↔ Zephyr', topic: 'Fleet dispatch optimization', status: 'in-progress' as const, eta: '1m' },
            ].map((neg) => (
              <div key={neg.topic} className="glass rounded-lg p-2 border border-grid-gold/10">
                <p className="text-[10px] text-gray-400">{neg.between}</p>
                <p className="text-xs text-gray-200 my-1">{neg.topic}</p>
                <div className="flex items-center justify-between">
                  <StatusBadge status={neg.status === 'resolved' ? 'online' : neg.status === 'in-progress' ? 'processing' : 'idle'} label={neg.status} size="sm" />
                  {neg.eta !== '—' && <span className="text-[9px] text-gray-600">ETA: {neg.eta}</span>}
                </div>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>
    </motion.div>
  )
}
