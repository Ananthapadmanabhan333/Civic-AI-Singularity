export type Sector = 'energy' | 'water' | 'transport' | 'healthcare' | 'communications' | 'waste' | 'food' | 'education' | 'public-safety' | 'finance'

export type AlertSeverity = 'critical' | 'high' | 'medium' | 'low' | 'info'

export type AgentStatus = 'active' | 'idle' | 'processing' | 'error' | 'offline'

export type AgentCategory = 'infrastructure' | 'environment' | 'transport' | 'governance' | 'emergency' | 'analytics' | 'security'

export type InfrastructureHealth = 'optimal' | 'good' | 'fair' | 'degraded' | 'critical'

export interface TelemetryPoint {
  timestamp: number
  value: number
  label: string
}

export interface SensorReading {
  id: string
  type: string
  zone: string
  value: number
  unit: string
  status: 'online' | 'offline' | 'maintenance'
  lastUpdated: number
}

export interface Alert {
  id: string
  severity: AlertSeverity
  title: string
  message: string
  timestamp: number
  sector: Sector
  acknowledged: boolean
  source: string
}

export interface InfrastructureSector {
  id: Sector
  name: string
  health: InfrastructureHealth
  score: number
  metrics: Record<string, number>
  lastUpdated: number
}

export interface Agent {
  id: string
  name: string
  category: AgentCategory
  status: AgentStatus
  confidence: number
  decisions: number
  tasks: string[]
  memoryUsage: number
  uptime: number
}

export interface TransportMetric {
  intersectionId: string
  zone: string
  congestion: 'low' | 'moderate' | 'high' | 'severe'
  averageSpeed: number
  volume: number
  timestamp: number
}

export interface EnvironmentMetric {
  zone: string
  aqi: number
  temperature: number
  humidity: number
  windSpeed: number
  noiseLevel: number
  rainfall: number
  timestamp: number
}

export interface SocietalHealth {
  overall: number
  education: number
  healthcare: number
  safety: number
  environment: number
  infrastructure: number
  economy: number
  timestamp: number
}

export interface GovernanceAction {
  id: string
  type: string
  status: 'pending' | 'approved' | 'rejected' | 'executed'
  initiatedBy: string
  description: string
  timestamp: number
  impact: string
}

export interface EmergencyEvent {
  id: string
  type: string
  severity: AlertSeverity
  location: string
  status: 'active' | 'responding' | 'contained' | 'resolved'
  affectedPopulation: number
  timestamp: number
  resources: string[]
  description: string
}

export interface DigitalTwinEntity {
  id: string
  type: string
  status: string
  position: { x: number; y: number; z: number }
  properties: Record<string, any>
}
