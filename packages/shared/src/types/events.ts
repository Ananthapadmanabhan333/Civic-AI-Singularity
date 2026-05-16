import {
  InfrastructureSector, AlertSeverity, GeoPosition, RiskLevel,
  CivilizationEvent, AutonomousDecision, AIReasoningTrace, CivicMemoryEntry
} from './civic';

export type EventCategory = 'infrastructure' | 'traffic' | 'environment' | 'emergency' | 'governance' | 'security' | 'anomaly';

export interface DomainEvent {
  id: string;
  type: string;
  version: number;
  category: EventCategory;
  source: string;
  timestamp: string;
  correlationId: string;
  causationId?: string;
  data: Record<string, unknown>;
  metadata: EventMetadata;
}

export interface EventMetadata {
  producer: string;
  schemaVersion: number;
  contentType: string;
  priority: number;
  ttl: number;
  region: string;
  sector: InfrastructureSector;
  traceId: string;
}

export interface EventEnvelope {
  event: DomainEvent;
  headers: Record<string, string>;
  partitionKey: string;
  publishedAt: string;
}

export interface Command {
  id: string;
  type: string;
  target: string;
  payload: Record<string, unknown>;
  timestamp: string;
  authority: string;
  ttl: number;
}

export interface InfrastructureEvent extends DomainEvent {
  category: 'infrastructure';
  data: {
    sector: InfrastructureSector;
    nodeId: string;
    metric: string;
    value: number;
    threshold: number;
    status: string;
  };
}

export interface TrafficEvent extends DomainEvent {
  category: 'traffic';
  data: {
    roadId: string;
    condition: string;
    averageSpeed: number;
    congestionIndex: number;
    incident?: boolean;
  };
}

export interface EmergencyEvent extends DomainEvent {
  category: 'emergency';
  data: {
    emergencyType: string;
    severity: AlertSeverity;
    location: GeoPosition;
    affectedArea: GeoPosition[];
    affectedPopulation: number;
    resourcesDeployed: string[];
    coordinationId: string;
  };
}

export interface EnvironmentEvent extends DomainEvent {
  category: 'environment';
  data: {
    sensorType: string;
    value: number;
    threshold: number;
    alert: boolean;
    region: string;
  };
}

export interface GovernanceEvent extends DomainEvent {
  category: 'governance';
  data: {
    action: string;
    policy: string;
    initiatedBy: string;
    approvalStatus: string;
    automationLevel: number;
  };
}

export interface AnomalyEvent extends DomainEvent {
  category: 'anomaly';
  data: {
    anomalyType: string;
    score: number;
    baseline: number;
    deviation: number;
    affectedComponents: string[];
    predictedImpact: RiskLevel;
  };
}

export interface EventStore {
  append(event: DomainEvent): Promise<void>;
  readStream(streamId: string, fromVersion?: number): Promise<DomainEvent[]>;
  readCategory(category: EventCategory, from: string, to: string): Promise<DomainEvent[]>;
  replay(streamId: string, toVersion?: number): Promise<void>;
}

export { CivilizationEvent, AutonomousDecision, AIReasoningTrace, CivicMemoryEntry, InfrastructureSector, AlertSeverity, GeoPosition, RiskLevel };
