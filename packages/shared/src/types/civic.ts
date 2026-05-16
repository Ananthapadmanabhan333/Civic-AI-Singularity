export type CivilizationStatus = 'operational' | 'degraded' | 'critical' | 'recovering' | 'evolving';

export type InfrastructureSector =
  | 'power_grid'
  | 'water_distribution'
  | 'transportation'
  | 'telecommunications'
  | 'healthcare'
  | 'waste_management'
  | 'environmental'
  | 'emergency_services'
  | 'government'
  | 'education';

export type RiskLevel = 'low' | 'moderate' | 'elevated' | 'high' | 'severe' | 'critical';

export type AlertSeverity = 'info' | 'warning' | 'error' | 'critical' | 'emergency';

export type CoordinationStrategy = 'centralized' | 'distributed' | 'federated' | 'autonomous' | 'hybrid';

export interface GeoPosition {
  latitude: number;
  longitude: number;
  altitude?: number;
  accuracy?: number;
}

export interface GeoBounds {
  north: number;
  south: number;
  east: number;
  west: number;
}

export interface TimeSeriesPoint<T = number> {
  timestamp: string;
  value: T;
  confidence?: number;
  labels?: Record<string, string>;
}

export interface CivicMetric {
  id: string;
  name: string;
  value: number;
  unit: string;
  timestamp: string;
  sector: InfrastructureSector;
  region: string;
  health: number;
  trend: 'improving' | 'stable' | 'declining' | 'critical';
  forecast?: TimeSeriesPoint[];
  anomalyScore?: number;
}

export interface InfrastructureNode {
  id: string;
  type: string;
  name: string;
  sector: InfrastructureSector;
  position: GeoPosition;
  status: 'active' | 'degraded' | 'failed' | 'maintenance';
  health: number;
  capacity: number;
  load: number;
  lastUpdated: string;
  metadata: Record<string, unknown>;
}

export interface InfrastructureEdge {
  source: string;
  target: string;
  type: string;
  capacity: number;
  utilization: number;
  latency: number;
  status: 'active' | 'congested' | 'failed';
}

export interface InfrastructureGraph {
  nodes: InfrastructureNode[];
  edges: InfrastructureEdge[];
  topology: 'mesh' | 'star' | 'ring' | 'tree' | 'hybrid';
}

export interface SocietalHealthScore {
  overall: number;
  infrastructure: number;
  environment: number;
  safety: number;
  mobility: number;
  utilities: number;
  digital: number;
  timestamp: string;
}

export interface CivilizationEvent {
  id: string;
  type: string;
  severity: AlertSeverity;
  title: string;
  description: string;
  sector: InfrastructureSector;
  regions: string[];
  timestamp: string;
  source: string;
  status: 'active' | 'acknowledged' | 'resolved' | 'monitoring';
  correlationId?: string;
  metadata?: Record<string, unknown>;
}

export interface AIReasoningTrace {
  agentId: string;
  timestamp: string;
  input: Record<string, unknown>;
  reasoning: string;
  action: string;
  confidence: number;
  alternatives: string[];
  metrics: Record<string, number>;
}

export interface AutonomousDecision {
  id: string;
  agentId: string;
  type: string;
  action: string;
  reasoning: string;
  confidence: number;
  status: 'pending' | 'executed' | 'validated' | 'rolled_back';
  impact: {
    sectors: InfrastructureSector[];
    regions: string[];
    estimatedValue: number;
    riskScore: number;
  };
  timestamp: string;
  executedAt?: string;
  validatedAt?: string;
}

export interface CivicMemoryEntry {
  id: string;
  type: 'observation' | 'decision' | 'outcome' | 'policy' | 'anomaly' | 'adaptation';
  timestamp: string;
  content: Record<string, unknown>;
  embedding?: number[];
  importance: number;
  ttl: number;
}
