export type AgentRole =
  | 'transportation_intelligence'
  | 'utility_optimization'
  | 'disaster_response'
  | 'environmental_intelligence'
  | 'infrastructure_recovery'
  | 'healthcare_coordination'
  | 'governance_intelligence'
  | 'urban_planning'
  | 'emergency_routing'
  | 'traffic_cognition'
  | 'citizen_services'
  | 'infrastructure_security'
  | 'predictive_risk'
  | 'smart_grid';

export type AgentStatus = 'active' | 'reasoning' | 'executing' | 'learning' | 'idle' | 'error';

export type AgentCapability =
  | 'predictive_analytics' | 'reinforcement_optimization' | 'graph_reasoning' | 'causal_inference'
  | 'anomaly_detection' | 'resource_allocation' | 'route_planning' | 'policy_generation'
  | 'risk_assessment' | 'pattern_recognition' | 'coordination' | 'simulation';

export interface CivicAgent {
  id: string;
  name: string;
  role: AgentRole;
  status: AgentStatus;
  capabilities: AgentCapability[];
  jurisdiction: string[];
  memory: CivicMemory[];
  modelVersion: string;
  uptime: number;
  decisions: number;
  confidence: number;
  lastActive: string;
}

export interface CivicMemory {
  id: string;
  type: 'episodic' | 'semantic' | 'procedural' | 'spatial';
  content: string;
  embedding: number[];
  importance: number;
  timestamp: string;
  ttl: number;
  accessCount: number;
}

export interface AgentMessage {
  id: string;
  from: string;
  to: string;
  type: 'request' | 'response' | 'coordinate' | 'negotiate' | 'inform' | 'alert';
  content: Record<string, unknown>;
  priority: number;
  timestamp: string;
  requiresResponse: boolean;
  responseTo?: string;
}

export interface AgentNegotiation {
  id: string;
  participants: string[];
  resource: string;
  proposals: AgentProposal[];
  status: 'active' | 'accepted' | 'rejected' | 'compromised';
  startedAt: string;
  resolvedAt?: string;
}

export interface AgentProposal {
  agentId: string;
  allocation: number;
  reasoning: string;
  confidence: number;
  timestamp: string;
}

export interface CollectiveIntelligence {
  consensusScore: number;
  confidence: number;
  insights: string[];
  recommendations: AgentRecommendation[];
  timestamp: string;
}

export interface AgentRecommendation {
  agentId: string;
  action: string;
  priority: number;
  impact: number;
  confidence: number;
  reasoning: string;
}

export interface MultiAgentOrchestration {
  id: string;
  objective: string;
  coordinator: string;
  participants: string[];
  plan: AgentTask[];
  status: 'planning' | 'executing' | 'completed' | 'failed';
  progress: number;
  startedAt: string;
  completedAt?: string;
}
