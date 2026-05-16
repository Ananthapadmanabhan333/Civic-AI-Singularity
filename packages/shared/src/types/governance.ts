export type PolicyStatus = 'active' | 'pending' | 'proposed' | 'archived' | 'draft';
export type GovernanceAction = 'create_policy' | 'modify_regulation' | 'allocate_resource' | 'approve_permit' | 'emergency_powers';

export interface DigitalGovernancePolicy {
  id: string;
  name: string;
  code: string;
  version: number;
  description: string;
  sector: string;
  jurisdiction: string[];
  rules: PolicyRule[];
  status: PolicyStatus;
  effectiveFrom: string;
  effectiveTo?: string;
  lastModified: string;
  createdBy: string;
  approvedBy?: string;
  impact: PolicyImpact;
}

export interface PolicyRule {
  id: string;
  condition: string;
  action: string;
  priority: number;
  exceptions: string[];
  autoExecute: boolean;
  evaluationMetric?: string;
}

export interface PolicyImpact {
  estimatedCost: number;
  estimatedBenefit: number;
  affectedPopulation: number;
  environmentalImpact: number;
  riskReduction: number;
}

export interface ResourceAllocation {
  id: string;
  type: 'budget' | 'personnel' | 'equipment' | 'supplies' | 'infrastructure';
  sector: string;
  region: string;
  amount: number;
  unit: string;
  priority: number;
  status: 'requested' | 'approved' | 'allocated' | 'dispatched' | 'utilized';
  requestedBy: string;
  approvedBy?: string;
  timestamp: string;
}

export interface AutonomousGovernanceAction {
  id: string;
  type: GovernanceAction;
  initiator: 'ai_agent' | 'human' | 'system';
  policy: string;
  description: string;
  reasoning: string;
  riskAnalysis: number;
  approvalRequired: boolean;
  status: 'proposed' | 'approved' | 'executed' | 'reverted' | 'failed';
  executedAt?: string;
  outcome?: string;
}

export interface DigitalIdentity {
  id: string;
  type: 'citizen' | 'entity' | 'device' | 'system' | 'agent';
  credentials: string[];
  attributes: Record<string, unknown>;
  permissions: string[];
  authenticationMethod: string[];
  lastAuthenticated: string;
}

export interface PermitLicense {
  id: string;
  type: string;
  holder: string;
  issuedAt: string;
  expiresAt: string;
  status: 'active' | 'expired' | 'suspended' | 'revoked';
  conditions: string[];
  renewals: number;
}

export interface AuditTrail {
  id: string;
  action: string;
  actor: string;
  actorType: string;
  target: string;
  targetType: string;
  changes: Record<string, { from: unknown; to: unknown }>;
  timestamp: string;
  ipAddress: string;
  geoLocation?: GeoPosition;
  verified: boolean;
  hash: string;
}

export interface GovernanceMetrics {
  policiesActive: number;
  policiesProposed: number;
  actionsAutoExecuted: number;
  actionsApproved: number;
  averageApprovalTime: number;
  complianceRate: number;
  auditIntegrity: number;
  governanceEfficiency: number;
  citizenSatisfaction: number;
}
