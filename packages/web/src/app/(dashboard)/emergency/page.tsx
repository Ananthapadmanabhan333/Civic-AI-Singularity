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

const RESPONSE_TEAMS = [
  { name: 'Alpha Unit', type: 'Urban Rescue', status: 'deployed' as const, location: 'Sector 7', personnel: 24, equipment: 'Heavy' },
  { name: 'Bravo Unit', type: 'Fire Response', status: 'deployed' as const, location: 'Industrial Zone 4', personnel: 18, equipment: 'HAZMAT' },
  { name: 'Charlie Unit', type: 'Medical Response', status: 'standby' as const, location: 'HQ', personnel: 12, equipment: 'Medical' },
  { name: 'Delta Unit', type: 'Water Rescue', status: 'deployed' as const, location: 'Waterfront', personnel: 15, equipment: 'Marine' },
  { name: 'Echo Unit', type: 'Technical Rescue', status: 'standby' as const, location: 'HQ', personnel: 8, equipment: 'Specialized' },
]

const COMMUNICATION_CHANNELS = [
  { channel: 'Emergency Broadcast', status: 'active' as const, frequency: '162.400 MHz', coverage: '100%' },
  { channel: 'First Responder Net', status: 'active' as const, frequency: '155.340 MHz', coverage: '98%' },
  { channel: 'Inter-agency Link', status: 'active' as const, frequency: 'Encrypted IP', coverage: '100%' },
  { channel: 'Public Alert System', status: 'active' as const, frequency: 'SMS/CELL', coverage: '95%' },
]

const PROTOCOLS = [
  { name: 'Natural Disaster Response', status: 'active' as const, version: '3.2', lastUpdated: '2h ago' },
  { name: 'Industrial Accident Protocol', status: 'active' as const, version: '2.8', lastUpdated: '45m ago' },
  { name: 'Public Health Emergency', status: 'active' as const, version: '4.1', lastUpdated: '1d ago' },
  { name: 'Cyber-Physical Attack', status: 'active' as const, version: '2.0', lastUpdated: '3d ago' },
]

export default function EmergencyPage() {
  const { emergencies } = useCivicStore()

  return (
    <motion.div variants={container} initial="hidden" animate="show" className="space-y-4">
      <div className="mb-2">
        <h1 className="text-lg font-bold">Emergency Coordination Dashboard</h1>
        <p className="text-xs text-gray-500 mt-0.5">Centralized emergency response management and inter-agency coordination</p>
      </div>

      <motion.div variants={item} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-3">
        <MetricTile value={emergencies.length} label="Active Emergencies" icon="🚨" trend={emergencies.length > 0 ? 'up' : 'down'} color="red" />
        <MetricTile value="4" label="Response Teams Deployed" icon="👨‍🚒" trend="up" color="gold" />
        <MetricTile value="78%" label="Resource Readiness" icon="📦" trend="up" color="green" />
        <MetricTile value="2.4 min" label="Avg Response Time" icon="⏱️" trend="down" trendValue="-30s vs target" color="cyber" />
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Active Emergency Overview" subtitle="Ongoing critical incidents" glow="red">
          <div className="space-y-2">
            {emergencies.map((em, i) => (
              <motion.div
                key={em.id}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: i * 0.1 }}
                className="glass rounded-lg p-3 border border-emergency-red/20"
              >
                <div className="flex items-center justify-between mb-2">
                  <div className="flex items-center gap-2">
                    <span className={`text-lg ${em.type === 'Fire' ? 'text-emergency-red' : 'text-cyan-400'}`}>
                      {em.type === 'Fire' ? '🔥' : '🌊'}
                    </span>
                    <span className="text-sm font-semibold text-gray-200">{em.type}</span>
                  </div>
                  <StatusBadge status={em.status === 'active' ? 'critical' : em.status === 'responding' ? 'degraded' : em.status === 'contained' ? 'fair' : 'optimal'} label={em.status} size="md" />
                </div>
                <p className="text-xs text-gray-400 mb-1">{em.location}</p>
                <p className="text-[10px] text-gray-500 mb-2">{em.description}</p>
                <div className="flex items-center justify-between text-[10px]">
                  <span className="text-gray-500">{em.affectedPopulation.toLocaleString()} affected</span>
                  <span className="text-gray-500">{em.resources.length} resources</span>
                </div>
              </motion.div>
            ))}
          </div>
        </GlassCard>

        <GlassCard title="Response Team Status" subtitle="Deployed emergency units" glow="gold">
          <div className="space-y-2">
            {RESPONSE_TEAMS.map((team, i) => (
              <motion.div
                key={team.name}
                initial={{ opacity: 0, y: 5 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.05 }}
                className="flex items-center justify-between py-2 border-b border-white/5 last:border-0"
              >
                <div>
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-gray-200 font-medium">{team.name}</span>
                    <StatusBadge status={team.status === 'deployed' ? 'online' : 'idle'} label={team.status} size="sm" />
                  </div>
                  <p className="text-[10px] text-gray-500 mt-0.5">{team.type} • {team.location}</p>
                </div>
                <div className="text-right text-[10px]">
                  <p className="text-gray-400">{team.personnel} personnel</p>
                  <p className="text-gray-600">{team.equipment}</p>
                </div>
              </motion.div>
            ))}
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <GlassCard title="Resource Allocation Map" subtitle="Deployment coverage overview" glow="cyber">
          <div className="relative w-full" style={{ paddingBottom: '50%' }}>
            <div className="absolute inset-0 bg-gray-900 rounded-lg overflow-hidden">
              <div className="grid-bg w-full h-full opacity-40" />
              <div className="absolute top-[20%] left-[30%] w-3 h-3 rounded-full bg-emergency-red animate-pulse-dot" />
              <div className="absolute top-[40%] left-[55%] w-3 h-3 rounded-full bg-emergency-red animate-pulse-dot" style={{ animationDelay: '0.5s' }} />
              <div className="absolute top-[60%] left-[25%] w-2 h-2 rounded-full bg-grid-gold animate-pulse-dot" style={{ animationDelay: '1s' }} />
              <div className="absolute bottom-2 left-2 text-[9px] text-gray-600 font-mono">
                ▸ Active Incidents: {emergencies.length}
              </div>
              <div className="absolute bottom-2 right-2 flex items-center gap-2 text-[8px]">
                <span className="flex items-center gap-1"><span className="w-1.5 h-1.5 rounded-full bg-emergency-red" /> Critical</span>
                <span className="flex items-center gap-1"><span className="w-1.5 h-1.5 rounded-full bg-grid-gold" /> Standby</span>
              </div>
            </div>
          </div>
        </GlassCard>

        <GlassCard title="Emergency Timeline" subtitle="Critical event chronology" glow="red">
          <div className="space-y-1">
            {[
              { time: '14:20', event: 'Fire reported - Industrial Zone 4', severity: 'critical' as const },
              { time: '14:18', event: 'Flood escalation - Sector 7 Waterfront', severity: 'high' as const },
              { time: '14:15', event: 'Alpha Unit deployed to Sector 7', severity: 'info' as const },
              { time: '14:10', event: 'Evacuation order issued - Zone 4', severity: 'critical' as const },
              { time: '14:05', event: 'Emergency broadcast activated', severity: 'high' as const },
              { time: '14:00', event: 'Initial 911 calls received', severity: 'info' as const },
            ].map((entry, i) => (
              <div key={i} className="flex items-start gap-2 py-1.5 border-b border-white/5 last:border-0">
                <span className="text-gray-600 font-mono text-[10px] w-12">{entry.time}</span>
                <span className={`w-1.5 h-1.5 rounded-full mt-1 ${entry.severity === 'critical' ? 'bg-emergency-red' : entry.severity === 'high' ? 'bg-orange-400' : 'bg-cyber-blue'}`} />
                <span className="text-xs text-gray-300 flex-1">{entry.event}</span>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>

      <motion.div variants={item} className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <GlassCard title="Communication Channels" subtitle="Active emergency communications" glow="cyber">
          <div className="space-y-2">
            {COMMUNICATION_CHANNELS.map((ch) => (
              <div key={ch.channel} className="flex items-center justify-between py-1.5 border-b border-white/5 last:border-0">
                <div>
                  <p className="text-xs text-gray-300">{ch.channel}</p>
                  <p className="text-[9px] text-gray-600 font-mono">{ch.frequency}</p>
                </div>
                <div className="text-right">
                  <StatusBadge status={ch.status} size="sm" />
                  <p className="text-[9px] text-gray-600 mt-0.5">{ch.coverage} coverage</p>
                </div>
              </div>
            ))}
          </div>
        </GlassCard>

        <GlassCard title="Emergency Protocol Status" subtitle="Active response protocols" glow="gold">
          <div className="space-y-2">
            {PROTOCOLS.map((p) => (
              <div key={p.name} className="flex items-center justify-between py-1.5 border-b border-white/5 last:border-0">
                <div>
                  <p className="text-xs text-gray-300">{p.name}</p>
                  <p className="text-[9px] text-gray-600">v{p.version} • Updated {p.lastUpdated}</p>
                </div>
                <StatusBadge status="online" label={p.status} size="sm" />
              </div>
            ))}
          </div>
        </GlassCard>

        <GlassCard title="Coordination Status" subtitle="Inter-agency collaboration" glow="green">
          <div className="space-y-2">
            {[
              { agency: 'Fire Department', status: 'connected' as const, latency: '12ms' },
              { agency: 'Police Department', status: 'connected' as const, latency: '8ms' },
              { agency: 'EMS Services', status: 'connected' as const, latency: '15ms' },
              { agency: 'National Guard', status: 'standby' as const, latency: '—' },
              { agency: 'FEMA', status: 'connected' as const, latency: '45ms' },
              { agency: 'Red Cross', status: 'connected' as const, latency: '22ms' },
            ].map((agency) => (
              <div key={agency.agency} className="flex items-center justify-between py-1 border-b border-white/5 last:border-0">
                <span className="text-xs text-gray-300">{agency.agency}</span>
                <div className="flex items-center gap-2">
                  <StatusBadge status={agency.status === 'connected' ? 'online' : 'idle'} size="sm" />
                  <span className="text-[10px] text-gray-500">{agency.latency}</span>
                </div>
              </div>
            ))}
          </div>
        </GlassCard>
      </motion.div>
    </motion.div>
  )
}
