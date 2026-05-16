import { RiskLevel, AlertSeverity, InfrastructureSector } from './types/civic';

export const CIVIC_SYSTEM_VERSION = '1.0.0';
export const CIVIC_NAMESPACE = 'civic-ai-singularity';

export const SECTORS: InfrastructureSector[] = [
  'power_grid', 'water_distribution', 'transportation', 'telecommunications',
  'healthcare', 'waste_management', 'environmental', 'emergency_services',
  'government', 'education'
];

export const SECTOR_LABELS: Record<InfrastructureSector, string> = {
  power_grid: 'Power Grid',
  water_distribution: 'Water Distribution',
  transportation: 'Transportation',
  telecommunications: 'Telecommunications',
  healthcare: 'Healthcare',
  waste_management: 'Waste Management',
  environmental: 'Environmental',
  emergency_services: 'Emergency Services',
  government: 'Government',
  education: 'Education',
};

export const SECTOR_COLORS: Record<InfrastructureSector, string> = {
  power_grid: '#f59e0b',
  water_distribution: '#06b6d4',
  transportation: '#8b5cf6',
  telecommunications: '#3b82f6',
  healthcare: '#ef4444',
  waste_management: '#84cc16',
  environmental: '#22c55e',
  emergency_services: '#f97316',
  government: '#6366f1',
  education: '#14b8a6',
};

export const ALERT_COLORS: Record<AlertSeverity, string> = {
  info: '#3b82f6',
  warning: '#f59e0b',
  error: '#f97316',
  critical: '#ef4444',
  emergency: '#dc2626',
};

export const RISK_COLORS: Record<RiskLevel, string> = {
  low: '#22c55e',
  moderate: '#84cc16',
  elevated: '#f59e0b',
  high: '#f97316',
  severe: '#ef4444',
  critical: '#dc2626',
};

export const TRAFFIC_CONDITION_COLORS = {
  free_flow: '#22c55e',
  moderate: '#84cc16',
  heavy: '#f59e0b',
  congested: '#ef4444',
  gridlock: '#dc2626',
};

export const AGENT_ROLE_LABELS: Record<string, string> = {
  transportation_intelligence: 'Transportation Intelligence',
  utility_optimization: 'Utility Optimization',
  disaster_response: 'Disaster Response',
  environmental_intelligence: 'Environmental Intelligence',
  infrastructure_recovery: 'Infrastructure Recovery',
  healthcare_coordination: 'Healthcare Coordination',
  governance_intelligence: 'Governance Intelligence',
  urban_planning: 'Urban Planning',
  emergency_routing: 'Emergency Routing',
  traffic_cognition: 'Traffic Cognition',
  citizen_services: 'Citizen Services',
  infrastructure_security: 'Infrastructure Security',
  predictive_risk: 'Predictive Risk',
  smart_grid: 'Smart Grid',
};

export const API_ENDPOINTS = {
  telemetry: '/api/v1/telemetry',
  infrastructure: '/api/v1/infrastructure',
  transportation: '/api/v1/transportation',
  environment: '/api/v1/environment',
  governance: '/api/v1/governance',
  agents: '/api/v1/agents',
  digitalTwin: '/api/v1/digital-twin',
  analytics: '/api/v1/analytics',
  emergency: '/api/v1/emergency',
  events: '/api/v1/events',
};

export const REGIONS = [
  'north_zone', 'south_zone', 'east_zone', 'west_zone', 'central_zone',
  'northeast_zone', 'coastal_zone', 'capital_region', 'industrial_corridor',
  'smart_city_cluster'
];

export const REGION_LABELS: Record<string, string> = {
  north_zone: 'North Zone', south_zone: 'South Zone', east_zone: 'East Zone',
  west_zone: 'West Zone', central_zone: 'Central Zone', northeast_zone: 'Northeast Zone',
  coastal_zone: 'Coastal Zone', capital_region: 'Capital Region',
  industrial_corridor: 'Industrial Corridor', smart_city_cluster: 'Smart City Cluster',
};

export const TELEMETRY_INTERVALS = {
  REAL_TIME: 1000,
  FAST: 5000,
  NORMAL: 15000,
  SLOW: 60000,
  INFREQUENT: 300000,
};

export const DIGITAL_TWIN_DEFAULTS = {
  UPDATE_INTERVAL: 100,
  RENDER_QUALITY: 'high',
  MAX_ENTITIES: 10000,
  LOD_LEVELS: 4,
};

export const REALTIME_CHANNELS = {
  INFRASTRUCTURE: 'civic:infrastructure',
  TRAFFIC: 'civic:traffic',
  ENVIRONMENT: 'civic:environment',
  EMERGENCY: 'civic:emergency',
  TELEMETRY: 'civic:telemetry',
  AGENTS: 'civic:agents',
  ALERTS: 'civic:alerts',
};
