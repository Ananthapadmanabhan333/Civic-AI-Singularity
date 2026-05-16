import { create } from 'zustand'
import type {
  InfrastructureSector,
  Alert,
  Agent,
  TransportMetric,
  EnvironmentMetric,
  SocietalHealth,
  GovernanceAction,
  EmergencyEvent,
} from '@/types'

const AGENTS: Agent[] = [
  { id: 'a1', name: 'Athena', category: 'governance', status: 'active', confidence: 97.2, decisions: 15420, tasks: ['Policy Analysis', 'Resource Allocation'], memoryUsage: 68, uptime: 342 },
  { id: 'a2', name: 'Nexus', category: 'infrastructure', status: 'active', confidence: 95.8, decisions: 28910, tasks: ['Grid Monitoring', 'Load Balancing'], memoryUsage: 72, uptime: 298 },
  { id: 'a3', name: 'Aether', category: 'environment', status: 'processing', confidence: 93.4, decisions: 12340, tasks: ['AQI Analysis', 'Weather Prediction'], memoryUsage: 85, uptime: 276 },
  { id: 'a4', name: 'Meridian', category: 'transport', status: 'active', confidence: 96.1, decisions: 34210, tasks: ['Traffic Optimization', 'Route Planning'], memoryUsage: 62, uptime: 312 },
  { id: 'a5', name: 'Sentinel', category: 'security', status: 'active', confidence: 98.7, decisions: 8930, tasks: ['Threat Detection', 'Access Control'], memoryUsage: 55, uptime: 410 },
  { id: 'a6', name: 'Aegis', category: 'emergency', status: 'idle', confidence: 94.5, decisions: 6720, tasks: ['Disaster Response', 'Resource Coordination'], memoryUsage: 45, uptime: 198 },
  { id: 'a7', name: 'Oculus', category: 'analytics', status: 'processing', confidence: 96.9, decisions: 45670, tasks: ['Trend Analysis', 'Predictive Modeling'], memoryUsage: 90, uptime: 520 },
  { id: 'a8', name: 'Terra', category: 'environment', status: 'active', confidence: 92.3, decisions: 7890, tasks: ['Soil Analysis', 'Water Management'], memoryUsage: 58, uptime: 234 },
  { id: 'a9', name: 'Cortex', category: 'governance', status: 'processing', confidence: 95.6, decisions: 21340, tasks: ['Policy Simulation', 'Impact Analysis'], memoryUsage: 78, uptime: 287 },
  { id: 'a10', name: 'Flux', category: 'infrastructure', status: 'active', confidence: 94.8, decisions: 16780, tasks: ['Power Distribution', 'Load Forecasting'], memoryUsage: 63, uptime: 256 },
  { id: 'a11', name: 'Zephyr', category: 'transport', status: 'idle', confidence: 91.2, decisions: 9840, tasks: ['Fleet Management', 'Route Analysis'], memoryUsage: 41, uptime: 187 },
  { id: 'a12', name: 'Lumen', category: 'analytics', status: 'active', confidence: 97.8, decisions: 32560, tasks: ['Data Visualization', 'Report Generation'], memoryUsage: 71, uptime: 356 },
  { id: 'a13', name: 'Pulse', category: 'security', status: 'processing', confidence: 96.4, decisions: 11540, tasks: ['Network Monitoring', 'Anomaly Detection'], memoryUsage: 82, uptime: 289 },
  { id: 'a14', name: 'Harmony', category: 'governance', status: 'active', confidence: 93.7, decisions: 14230, tasks: ['Social Services', 'Community Engagement'], memoryUsage: 52, uptime: 198 },
]

interface CivicState {
  infrastructure: InfrastructureSector[]
  alerts: Alert[]
  agents: Agent[]
  transportMetrics: TransportMetric[]
  environmentMetrics: EnvironmentMetric[]
  societalHealth: SocietalHealth
  governanceActions: GovernanceAction[]
  emergencies: EmergencyEvent[]
  uptime: number
  systemStatus: 'online' | 'degraded' | 'offline'

  updateInfrastructure: (sectorId: string, updates: Partial<InfrastructureSector>) => void
  addAlert: (alert: Alert) => void
  acknowledgeAlert: (id: string) => void
  updateAgent: (id: string, updates: Partial<Agent>) => void
  setSocietalHealth: (health: SocietalHealth) => void
  addGovernanceAction: (action: GovernanceAction) => void
  updateEmergency: (id: string, updates: Partial<EmergencyEvent>) => void
  updateSystemStatus: (status: 'online' | 'degraded' | 'offline') => void
  tickUptime: () => void
}

function generateInfrastructure(): InfrastructureSector[] {
  return [
    { id: 'energy', name: 'Energy Grid', health: 'good', score: 87, metrics: { frequency: 50.2, voltage: 230, load: 72, renewable: 34 }, lastUpdated: Date.now() },
    { id: 'water', name: 'Water Distribution', health: 'optimal', score: 93, metrics: { pressure: 4.2, flow: 320, quality: 98.5, reservoir: 76 }, lastUpdated: Date.now() },
    { id: 'transport', name: 'Transportation', health: 'fair', score: 71, metrics: { congestion: 45, avgSpeed: 38, transitOnTime: 82, incidents: 12 }, lastUpdated: Date.now() },
    { id: 'healthcare', name: 'Healthcare', health: 'good', score: 84, metrics: { bedOccupancy: 68, erWait: 24, staffAvailable: 92, icuCapacity: 73 }, lastUpdated: Date.now() },
    { id: 'communications', name: 'Communications', health: 'optimal', score: 96, metrics: { uptime: 99.9, bandwidth: 89, latency: 12, coverage: 97 }, lastUpdated: Date.now() },
    { id: 'waste', name: 'Waste Management', health: 'good', score: 82, metrics: { collection: 88, recycling: 45, processing: 76, landfill: 62 }, lastUpdated: Date.now() },
  ]
}

function generateAlerts(): Alert[] {
  const now = Date.now()
  return [
    { id: 'al1', severity: 'critical', title: 'Grid Frequency Anomaly', message: 'Frequency deviation detected in Sector 7', timestamp: now - 120000, sector: 'energy', acknowledged: false, source: 'Nexus' },
    { id: 'al2', severity: 'high', title: 'Traffic Congestion Spike', message: 'I-95 corridor at 94% capacity', timestamp: now - 240000, sector: 'transport', acknowledged: false, source: 'Meridian' },
    { id: 'al3', severity: 'medium', title: 'Water Pressure Drop', message: 'Zone 4 pressure below threshold', timestamp: now - 360000, sector: 'water', acknowledged: false, source: 'Terra' },
    { id: 'al4', severity: 'low', title: 'Routine Maintenance', message: 'Scheduled grid maintenance in Sector 12', timestamp: now - 600000, sector: 'energy', acknowledged: true, source: 'Flux' },
    { id: 'al5', severity: 'info', title: 'System Update', message: 'AI model v3.2 deployed successfully', timestamp: now - 900000, sector: 'communications', acknowledged: true, source: 'Oculus' },
    { id: 'al6', severity: 'high', title: 'Air Quality Warning', message: 'AQI exceeding 150 in industrial zones', timestamp: now - 180000, sector: 'energy', acknowledged: false, source: 'Aether' },
    { id: 'al7', severity: 'medium', title: 'Hospital Bed Capacity', message: '3 hospitals above 85% capacity', timestamp: now - 480000, sector: 'healthcare', acknowledged: false, source: 'Athena' },
  ]
}

export const useCivicStore = create<CivicState>((set) => ({
  infrastructure: generateInfrastructure(),
  alerts: generateAlerts(),
  agents: AGENTS,
  transportMetrics: Array.from({ length: 12 }, (_, i) => ({
    intersectionId: `int-${i + 1}`,
    zone: ['Downtown', 'Midtown', 'Uptown', 'Suburbs', 'Industrial', 'Commercial', 'Residential', 'Waterfront', 'Tech Hub', 'Airport', 'Port', 'University'][i],
    congestion: (['low', 'moderate', 'high', 'severe'] as const)[i % 4],
    averageSpeed: 20 + Math.random() * 50,
    volume: Math.floor(500 + Math.random() * 3000),
    timestamp: Date.now(),
  })),
  environmentMetrics: Array.from({ length: 8 }, (_, i) => ({
    zone: ['Downtown', 'Industrial', 'Residential', 'Suburbs', 'Waterfront', 'Park', 'Tech Hub', 'Airport'][i],
    aqi: Math.floor(30 + Math.random() * 120),
    temperature: 18 + Math.random() * 15,
    humidity: 40 + Math.random() * 40,
    windSpeed: 5 + Math.random() * 20,
    noiseLevel: 40 + Math.random() * 50,
    rainfall: Math.random() * 10,
    timestamp: Date.now(),
  })),
  societalHealth: {
    overall: 78,
    education: 82,
    healthcare: 76,
    safety: 84,
    environment: 71,
    infrastructure: 80,
    economy: 73,
    timestamp: Date.now(),
  },
  governanceActions: [],
  emergencies: [
    {
      id: 'em1', type: 'Flood', severity: 'high', location: 'Sector 7 - Waterfront District',
      status: 'responding', affectedPopulation: 45000, timestamp: Date.now() - 600000,
      resources: ['Rescue Team Alpha', 'Pumps Unit B', 'Medical Van 3'], description: 'Coastal flooding due to storm surge',
    },
    {
      id: 'em2', type: 'Fire', severity: 'critical', location: 'Industrial Zone 4',
      status: 'active', affectedPopulation: 12000, timestamp: Date.now() - 180000,
      resources: ['Fire Units 7,8,12', 'HAZMAT Team', 'Medical Response'], description: 'Chemical facility fire spreading',
    },
  ],
  uptime: 342,
  systemStatus: 'online',

  updateInfrastructure: (sectorId, updates) =>
    set((state) => ({
      infrastructure: state.infrastructure.map((s) =>
        s.id === sectorId ? { ...s, ...updates, lastUpdated: Date.now() } : s
      ),
    })),

  addAlert: (alert) =>
    set((state) => ({
      alerts: [alert, ...state.alerts].slice(0, 100),
    })),

  acknowledgeAlert: (id) =>
    set((state) => ({
      alerts: state.alerts.map((a) => (a.id === id ? { ...a, acknowledged: true } : a)),
    })),

  updateAgent: (id, updates) =>
    set((state) => ({
      agents: state.agents.map((a) => (a.id === id ? { ...a, ...updates } : a)),
    })),

  setSocietalHealth: (health) => set({ societalHealth: health }),

  addGovernanceAction: (action) =>
    set((state) => ({
      governanceActions: [action, ...state.governanceActions].slice(0, 50),
    })),

  updateEmergency: (id, updates) =>
    set((state) => ({
      emergencies: state.emergencies.map((e) => (e.id === id ? { ...e, ...updates } : e)),
    })),

  updateSystemStatus: (status) => set({ systemStatus: status }),

  tickUptime: () => set((state) => ({ uptime: state.uptime + 1 })),
}))
