'use client'

import { motion } from 'framer-motion'
import { GlassCard } from '@/components/ui/GlassCard'
import { MetricTile } from '@/components/ui/MetricTile'
import { StatusBadge } from '@/components/ui/StatusBadge'
import { DataStream } from '@/components/ui/DataStream'

const container = {
  hidden: { opacity: 0 },
  show: { opacity: 1, transition: { staggerChildren: 0.05 } },
}

const item = {
  hidden: { opacity: 0, y: 20 },
  show: { opacity: 1, y: 0 },
}

const THREATS = [
  { time: '14:23:01', type: 'Port Scan', source: '185.220.101.x', status: 'blocked' as const, severity: 'low' as const },
  { time: '14:21:45', type: 'Brute Force', source: '196.52.42.x', status: 'blocked' as const, severity: 'medium' as const },
  { time: '14:18:22', type: 'SQL Injection', source: '103.235.46.x', status: 'blocked' as const, severity: 'high' as const },
  { time: '14:12:09', type: 'DDoS Attempt', source: 'Multiple', status: 'mitigated' as const, severity: 'critical' as const },
  { time: '14:05:33', type: 'Phishing', source: 'Internal', status: 'contained' as const, severity: 'medium' as const },
]

const IAM_POLICIES = [
  { name: 'Root Access Control', status: 'active' as const, users: 3, lastAccess: '2m ago' },
  { name: 'Agent API Gateway', status: 'active' as const, users: 14, lastAccess: '30s ago' },
  { name: 'Emergency Override', status: 'active' as const, users: 8, lastAccess: '15m ago' },
  { name: 'Data Lake Access', status: 'active' as const, users: 22, lastAccess: '1m ago' },
  { name: 'Audit Log Export', status: 'active' as const, users: 5, lastAccess: '4h ago' },
  { name: 'System Configuration', status: 'active' as const, users: 4, lastAccess: '22m ago' },
]

const ENCRYPTION_STATUS = [
  { zone: 'Data at Rest', algorithm: 'AES-256-GCM', status: 'active' as const },
  { zone: 'Data in Transit', algorithm: 'TLS 1.3', status: 'active' as const },
  { zone: 'Agent Communication', algorithm: 'E2EE', status: 'active' as const },
  { zone: 'API Gateway', algorithm: 'mTLS', status: 'active' as const },
  { zone: 'Database', algorithm: 'AES-256-CBC', status: 'active' as const },
]

export default function SecurityPage() {
  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-4">
      <div className="mb-2">
        <h1 className="text-lg font-bold">Security & Governance</h1>
        <p className="text-xs text-gray-500 mt-0.5">Zero-trust security framework and cyber-physical defense monitoring</p>
      </div>

      <motion.div variants={item} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
        <MetricTile value="0" label="Active Threats" icon="🛡️" trend="stable" color="green" />
        <MetricTile value="2,847" label="Nodes Protected" icon="🔒" trend="up" color="cyber" />
        <MetricTile value="99.97%" label="Security Uptime" icon="📈" trend="up" color="green" />
        <MetricTile value="142" label="Threats Blocked Today" icon="🚫" trend="down" trendValue="-8% vs yesterday" color="red" />
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <GlassCard title="Zero-Trust Status" subtitle="Security posture indicators" glow="cyber">
          <div className="space-y-2">
            {[
              { label: 'Identity Verification', status: 'online' as const, value: '100%' },
              { label: 'Device Trust', status: 'online' as const, value: '98.2%' },
              { label: 'Network Segmentation', status: 'online' as const, value: '100%' },
              { label: 'Access Control', status: 'online' as const, value: '99.5%' },
              { label: 'Data Protection', status: 'online' as const, value: '100%' },
              { label: 'Threat Detection', status: 'online' as const, value: '99.8%' },
            ].map((item) => (
              <div key={item.label} className="flex items-center justify-between py-1 border-b border-white/5 last:border-0">
                <span className="text-xs text-gray-400">{item.label}</span>
                <div className="flex items-center gap-2">
                  <span className="text-xs font-mono text-cyber-blue">{item.value}</span>
                  <StatusBadge status={item.status} size="sm" />
                </div>
              </div>
            ))}
          </div>
        </GlassCard>

        <GlassCard title="Active Threats Feed" subtitle="Real-time security events" glow="red">
          <div className="space-y-1">
            {THREATS.map((threat, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.05 }}
                className="flex items-center gap-2 py-1.5 border-b border-white/5 last:border-0 text-xs"
              >
                <span className="text-gray-600 font-mono text-[10px] w-14">{threat.time}</span>
                <span className={`w-1.5 h-1.5 rounded-full ${threat.severity === 'critical' ? 'bg-emergency-red' : threat.severity === 'high' ? 'bg-orange-400' : threat.severity === 'medium' ? 'bg-grid-gold' : 'bg-cyber-blue'}`} />
                <div className="flex-1 min-w-0">
                  <p className="text-gray-300 truncate">{threat.type}</p>
                  <p className="text-[9px] text-gray-600">{threat.source}</p>
                </div>
                <StatusBadge status={threat.status === 'blocked' ? 'online' : threat.status === 'mitigated' ? 'degraded' : 'fair'} label={threat.status} size="sm" />
              </motion.div>
            ))}
          </div>
        </GlassCard>

        <GlassCard title="Cyber-Physical Metrics" subtitle="Security operations KPIs" glow="gold">
          <div className="grid grid-cols-2 gap-2">
            <div className="glass rounded-lg p-2 text-center">
              <p className="text-lg font-mono text-cyber-blue">0</p>
              <p className="text-[9px] text-gray-500">Active Breaches</p>
            </div>
            <div className="glass rounded-lg p-2 text-center">
              <p className="text-lg font-mono text-env-green">142</p>
              <p className="text-[9px] text-gray-500">Threats Blocked</p>
            </div>
            <div className="glass rounded-lg p-2 text-center">
              <p className="text-lg font-mono text-grid-gold">4.2s</p>
              <p className="text-[9px] text-gray-500">Response Time</p>
            </div>
            <div className="glass rounded-lg p-2 text-center">
              <p className="text-lg font-mono text-transport-purple">98.7%</p>
              <p className="text-[9px] text-gray-500">Detection Rate</p>
            </div>
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Access Control Matrix" subtitle="IAM policy status" glow="cyber">
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-cyber-blue/20 text-gray-500">
                  <th className="text-left py-2 pr-4 font-medium">Policy</th>
                  <th className="text-left py-2 pr-4 font-medium">Users</th>
                  <th className="text-left py-2 pr-4 font-medium">Last Access</th>
                  <th className="text-left py-2 font-medium">Status</th>
                </tr>
              </thead>
              <tbody>
                {IAM_POLICIES.map((policy, i) => (
                  <tr key={policy.name} className="border-b border-white/5 hover:bg-white/5">
                    <td className="py-2 pr-4 text-gray-300">{policy.name}</td>
                    <td className="py-2 pr-4 text-gray-400">{policy.users}</td>
                    <td className="py-2 pr-4 text-gray-500">{policy.lastAccess}</td>
                    <td className="py-2"><StatusBadge status={policy.status} size="sm" /></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </GlassCard>

        <GlassCard title="Encryption Status" subtitle="Data protection overview" glow="green">
          <div className="space-y-2">
            {ENCRYPTION_STATUS.map((enc) => (
              <div key={enc.zone} className="flex items-center justify-between py-2 border-b border-white/5 last:border-0">
                <div>
                  <p className="text-xs text-gray-300">{enc.zone}</p>
                  <p className="text-[9px] text-gray-500 font-mono">{enc.algorithm}</p>
                </div>
                <StatusBadge status={enc.status} label={enc.algorithm.includes('E2EE') ? 'End-to-End' : enc.status} size="sm" />
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item}>
        <GlassCard title="Audit Log Stream" subtitle="Continuous security event logging" glow="red">
          <DataStream lines={6} />
        </GlassCard>
      </motion.div>
    </motion.div>
  )
}
