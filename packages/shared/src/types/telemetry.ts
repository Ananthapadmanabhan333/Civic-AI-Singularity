export type TelemetrySource = 'sensor' | 'infrastructure' | 'traffic' | 'environment' | 'governance' | 'agent' | 'edge';

export interface TelemetryRecord {
  id: string;
  source: TelemetrySource;
  sourceId: string;
  timestamp: string;
  metric: string;
  value: number;
  unit: string;
  tags: Record<string, string>;
  region: string;
  sector: string;
  quality: number;
  labels?: Record<string, string>;
}

export interface TelemetryStream {
  streamId: string;
  source: TelemetrySource;
  metrics: string[];
  interval: number;
  lastValue: number;
  trend: 'up' | 'down' | 'stable';
  changeRate: number;
  anomalyScore: number;
}

export interface TraceSpan {
  traceId: string;
  spanId: string;
  parentSpanId?: string;
  serviceName: string;
  operation: string;
  startTime: string;
  endTime: string;
  duration: number;
  status: 'ok' | 'error' | 'degraded';
  tags: Record<string, string>;
  events: TraceEvent[];
}

export interface TraceEvent {
  timestamp: string;
  name: string;
  attributes: Record<string, string>;
}

export interface ServiceHealth {
  serviceId: string;
  serviceName: string;
  version: string;
  status: 'healthy' | 'degraded' | 'down';
  uptime: number;
  cpu: number;
  memory: number;
  requestRate: number;
  errorRate: number;
  p99Latency: number;
  lastChecked: string;
}

export interface ObservabilityMetrics {
  services: ServiceHealth[];
  traces: TraceSpan[];
  alerts: CivilizationEvent[];
  metrics: Record<string, number>;
  health: number;
}

export interface OperationalIntelligence {
  systemHealth: number;
  infrastructureHealth: number;
  serviceAvailability: number;
  incidentCount: number;
  meanTimeToDetect: number;
  meanTimeToRespond: number;
  meanTimeToResolve: number;
  changeFailureRate: number;
  deploymentFrequency: number;
}

export interface TelemetryQuery {
  metrics: string[];
  sources?: TelemetrySource[];
  regions?: string[];
  sectors?: string[];
  from: string;
  to: string;
  aggregation?: 'avg' | 'sum' | 'max' | 'min' | 'count' | 'p95' | 'p99';
  interval?: string;
}
