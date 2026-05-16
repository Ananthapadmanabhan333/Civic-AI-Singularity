package civic.platform

import future.keywords.if
import future.keywords.in
import future.keywords.contains

# =============================================================================
# Infrastructure Access Control
# =============================================================================

# Default deny
default allow = false

# Infrastructure access rules
allow if {
    input.action == "infrastructure:view"
    input.role in allowed_view_roles
    geo_within_jurisdiction(input.user_location, input.target_sector)
}

allow if {
    input.action == "infrastructure:modify"
    input.role in allowed_modify_roles
    geo_within_jurisdiction(input.user_location, input.target_sector)
    not system_suspended(input.target_sector)
}

allow if {
    input.action == "infrastructure:provision"
    input.role == "administrator"
    input.approval_workflow_completed == true
    input.target_sector in authorized_sectors(input.user)
}

allow if {
    input.action == "infrastructure:decommission"
    input.role == "administrator"
    input.approval_workflow_completed == true
    input.target_sector in authorized_sectors(input.user)
}

allow if {
    input.action == "infrastructure:override"
    input.role in allowed_override_roles
    input.emergency_session == true
    input.override_code_valid == true
    post_action_audit_configured(input.action)
}

# Emergency infrastructure control
allow if {
    input.action == "infrastructure:emergency_throttle"
    input.role in allowed_emergency_roles
    input.emergency_active == true
    input.emergency_protocol_activated == input.emergency_protocol_id
    geo_within_jurisdiction(input.user_location, input.target_sector)
    post_action_audit_configured(input.action)
}

allowed_view_roles := {"citizen", "operator", "analyst", "administrator", "emergency_responder", "system_agent", "auditor"}
allowed_modify_roles := {"operator", "administrator", "emergency_responder"}
allowed_override_roles := {"administrator", "emergency_responder"}
allowed_emergency_roles := {"emergency_responder", "administrator"}

authorized_sectors(user) := sectors {
    sectors := {sector |
        sector := user.jurisdiction[_]
    }
} else := all_sectors {
    user.role == "administrator"
}

all_sectors := {"power", "water", "transportation", "telecommunications", "healthcare", "emergency_services", "government"}

geo_within_jurisdiction(location, sector) if {
    location.region == sector.region
    location.zone == sector.zone
}

geo_within_jurisdiction(location, sector) if {
    input.role == "administrator"
}

geo_within_jurisdiction(location, sector) if {
    input.emergency_active == true
    location.region == sector.region
}

system_suspended(sector) if {
    data.civic_infrastructure.sectors[sector].status == "suspended"
}

# =============================================================================
# Emergency Override Validation
# =============================================================================

emergency_override_valid if {
    input.emergency_declared == true
    input.emergency_type in valid_emergency_types
    input.emergency_level in valid_emergency_levels
    override_authenticated(input)
    override_authorized(input)
}

emergency_override_valid if {
    input.auto_override == true
    input.system_detected_critical_anomaly == true
    input.anomaly_confidence >= 0.95
    override_authenticated(input)
    input.role == "system_agent"
    post_action_audit_configured(input.action)
}

valid_emergency_types := {"natural_disaster", "infrastructure_failure", "security_breach", "public_health_crisis", "civil_emergency", "cyber_attack"}
valid_emergency_levels := {1, 2, 3, 4, 5}

override_authenticated(input) if {
    input.mfa_verified == true
    input.session_valid == true
}

override_authorized(input) if {
    input.role in allowed_emergency_roles
    input.user.active_emergency_certification == true
    input.user.certification_expiry > time.now_ns()
}

override_authorized(input) if {
    input.role == "system_agent"
    input.agent.emergency_authorization == true
    input.agent.authorization_expiry > time.now_ns()
}

# Override scope validation
override_within_scope if {
    input.override_scope.sectors[_] == input.target_sector
    input.override_scope.region == input.user_location.region
}

override_within_scope if {
    input.role == "administrator"
}

# Override time limit (max 24 hours)
override_within_time_limit if {
    input.emergency_started_at > time.now_ns() - 86400000000000
}

override_within_time_limit if {
    input.emergency_extended == true
    input.emergency_extension_approved == true
    input.emergency_started_at > time.now_ns() - 259200000000000
}

# Emergency override deny reasons
deny["Emergency override denied: invalid emergency type"] if {
    input.action == "emergency:override"
    input.emergency_type
    not input.emergency_type in valid_emergency_types
}

deny["Emergency override denied: insufficient authentication"] if {
    input.action == "emergency:override"
    not override_authenticated(input)
}

deny["Emergency override denied: session expired"] if {
    input.action == "emergency:override"
    override_authenticated(input)
    input.emergency_started_at < time.now_ns() - 86400000000000
    not input.emergency_extended == true
}

# =============================================================================
# Audit Compliance
# =============================================================================

audit_compliant if {
    audit_logged(input)
    audit_log_integrity_verified(input)
    compliance_requirements_met(input)
}

audit_logged(input) if {
    data.civic_governance.audit_trail[input.audit_id].action == input.action
    data.civic_governance.audit_trail[input.audit_id].actor == input.user.id
    data.civic_governance.audit_trail[input.audit_id].timestamp == input.timestamp
}

audit_log_integrity_verified(input) if {
    stored_hash := data.civic_governance.audit_trail[input.audit_id].hash
    computed_hash := crypto.sha256(input.audit_content)
    stored_hash == computed_hash
}

audit_log_integrity_verified(input) if {
    input.audit_id == "pending"
    true
}

compliance_requirements_met(input) if {
    audit_record_complete(input)
}

audit_record_complete(input) if {
    input.audit_record.actor != ""
    input.audit_record.action != ""
    input.audit_record.target != ""
    input.audit_record.timestamp != ""
    input.audit_record.ip_address != ""
    input.audit_record.session_id != ""
}

audit_record_complete(input) if {
    input.role == "system_agent"
    input.audit_record.actor != ""
    input.audit_record.action != ""
    input.audit_record.timestamp != ""
}

# Post-action audit is required for sensitive operations
post_action_audit_configured(action) if {
    sensitive_actions := {"infrastructure:override", "emergency:activate", "policy:modify", "system:shutdown", "user:delete"}
    action in sensitive_actions
}

deny["Action not audit compliant"] if {
    input.action in {"infrastructure:override", "emergency:activate", "policy:modify", "system:shutdown", "user:delete"}
    not audit_compliant
}

# =============================================================================
# Resource Allocation Policies
# =============================================================================

resource_allocation_allowed if {
    input.resource.type in available_resources
    input.resource.quantity <= max_allocation(input.role, input.resource.type)
    resource_available(input.resource)
    quota_not_exceeded(input)
}

available_resources := {"compute", "memory", "storage", "network_bandwidth", "sensor_capacity", "edge_nodes", "database_connections"}

max_allocation(role, resource_type) := limits[role][resource_type] {
    limits := {
        "citizen": {"compute": 0.1, "memory": 0.5, "storage": 1, "network_bandwidth": 10, "sensor_capacity": 0, "edge_nodes": 0, "database_connections": 1},
        "operator": {"compute": 2, "memory": 4, "storage": 50, "network_bandwidth": 100, "sensor_capacity": 10, "edge_nodes": 1, "database_connections": 5},
        "analyst": {"compute": 4, "memory": 8, "storage": 200, "network_bandwidth": 200, "sensor_capacity": 50, "edge_nodes": 0, "database_connections": 10},
        "administrator": {"compute": 16, "memory": 32, "storage": 1000, "network_bandwidth": 1000, "sensor_capacity": 100, "edge_nodes": 10, "database_connections": 50},
        "emergency_responder": {"compute": 32, "memory": 64, "storage": 500, "network_bandwidth": 5000, "sensor_capacity": 200, "edge_nodes": 50, "database_connections": 100},
        "system_agent": {"compute": 8, "memory": 16, "storage": 100, "network_bandwidth": 500, "sensor_capacity": 100, "edge_nodes": 5, "database_connections": 20},
        "auditor": {"compute": 2, "memory": 4, "storage": 100, "network_bandwidth": 50, "sensor_capacity": 0, "edge_nodes": 0, "database_connections": 5}
    }
}

resource_available(resource) if {
    available := data.civic_infrastructure.resources[resource.type].available_capacity
    available >= resource.quantity
}

quota_not_exceeded(input) if {
    current_usage := data.civic_infrastructure.resource_quotas[input.user.id][input.resource.type].current_usage
    max_quota := data.civic_infrastructure.resource_quotas[input.user.id][input.resource.type].max_quota
    current_usage + input.resource.quantity <= max_quota
}

quota_not_exceeded(input) if {
    not data.civic_infrastructure.resource_quotas[input.user.id]
}

deny["Resource allocation denied: insufficient capacity"] if {
    input.action == "resource:allocate"
    not resource_available(input.resource)
}

deny["Resource allocation denied: quota exceeded"] if {
    input.action == "resource:allocate"
    not quota_not_exceeded(input)
}

deny["Resource allocation denied: role limit exceeded"] if {
    input.action == "resource:allocate"
    input.resource.quantity > max_allocation(input.role, input.resource.type)
}

# Emergency resource override
resource_allocation_allowed if {
    input.emergency_active == true
    input.emergency_resource_allocation == true
    input.resource.type in available_resources
    emergency_resource_available(input.resource)
}

emergency_resource_available(resource) if {
    emergency_pool := data.civic_infrastructure.resources[resource.type].emergency_reserve
    emergency_pool >= resource.quantity
}

# Sector-aware resource distribution
resource_allocation_allowed if {
    input.resource.sector_allocation
    sector_quota_available(input.resource.sector, input.resource.type)
}

sector_quota_available(sector, resource_type) if {
    sector_quota := data.civic_infrastructure.sector_quotas[sector][resource_type]
    sector_usage := data.civic_infrastructure.sector_usage[sector][resource_type]
    sector_usage + input.resource.quantity <= sector_quota.max
}

# =============================================================================
# Agent Authorization Rules
# =============================================================================

agent_action_allowed if {
    input.agent.role == "system_agent"
    input.agent.active == true
    input.agent.capabilities[input.action] == true
    agent_within_jurisdiction(input.agent, input.target_sector)
    action_within_confidence_threshold(input)
    action_not_restricted(input.action)
    agent_rate_limit_not_exceeded(input.agent)
}

agent_action_allowed if {
    input.agent.role == "system_agent"
    input.emergency_active == true
    input.agent.emergency_authorized == true
    action_not_restricted(input.action)
    emergency_action_within_bounds(input)
}

agent_action_allowed if {
    input.agent.role == "system_agent"
    input.action == "agent:report_anomaly"
    input.agent.active == true
}

agent_within_jurisdiction(agent, sector) if {
    agent.jurisdiction.sectors[_] == sector
    agent.jurisdiction.region == sector.region
}

agent_within_jurisdiction(agent, sector) if {
    agent.jurisdiction == "national"
}

action_within_confidence_threshold(input) if {
    threshold := data.civic_agents.policies[input.action].min_confidence
    input.confidence >= threshold
}

action_within_confidence_threshold(input) if {
    not data.civic_agents.policies[input.action]
}

action_not_restricted(action) if {
    restricted := {"policy:create", "user:manage", "system:shutdown", "security:configure", "encryption:manage", "emergency:declare", "role:modify"}
    not action in restricted
}

agent_rate_limit_not_exceeded(agent) if {
    window_start := time.now_ns() - 60000000000
    recent_actions := [action |
        action := data.civic_agents.agent_actions[agent.id][_]
        action.timestamp >= window_start
    ]
    count(recent_actions) <= 100
}

emergency_action_within_bounds(input) if {
    input.impact_score <= 0.8
    input.confidence >= 0.9
    input.action in data.civic_agents.emergency_actions[input.agent.emergency_level]
}

# Agent capability validation
agent_capability_valid if {
    required_capabilities := data.civic_agents.capabilities[input.action]
    every capability in required_capabilities {
        capability in input.agent.capabilities
    }
}

deny["Agent action denied: insufficient confidence"] if {
    input.agent.role == "system_agent"
    not action_within_confidence_threshold(input)
}

deny["Agent action denied: action restricted"] if {
    input.agent.role == "system_agent"
    action_not_restricted(input.action) == false
}

deny["Agent action denied: rate limit exceeded"] if {
    input.agent.role == "system_agent"
    not agent_rate_limit_not_exceeded(input.agent)
}

deny["Agent action denied: missing required capabilities"] if {
    input.agent.role == "system_agent"
    not agent_capability_valid
}

deny["Agent action denied: agent inactive"] if {
    input.agent.role == "system_agent"
    input.agent.active != true
}

# =============================================================================
# Data Access Policies
# =============================================================================

data_access_allowed if {
    input.data.classification == "public"
}

data_access_allowed if {
    input.data.classification == "internal"
    input.role in {"operator", "analyst", "administrator", "emergency_responder", "system_agent", "auditor"}
}

data_access_allowed if {
    input.data.classification == "sensitive"
    input.role in {"administrator", "auditor"}
}

data_access_allowed if {
    input.data.classification == "critical"
    input.role == "administrator"
    input.justification_provided == true
    input.access_logged == true
}

data_access_allowed if {
    input.data.classification == "critical"
    input.role == "auditor"
    input.read_only == true
}

deny["Data access denied: insufficient clearance"] if {
    not data_access_allowed
}

# =============================================================================
# Policy Validation
# =============================================================================

policy_valid if {
    input.policy.schema_version == "1.0.0"
    input.policy.effective_date != ""
    input.policy.name != ""
    input.policy.rules != null
    policy_rules_valid(input.policy.rules)
    policy_has_valid_jurisdiction(input.policy)
}

policy_rules_valid(rules) if {
    every rule in rules {
        rule.condition != ""
        rule.effect in {"allow", "deny"}
    }
}

policy_has_valid_jurisdiction(policy) if {
    policy.jurisdiction.sectors[_] != ""
    policy.jurisdiction.region != ""
}

deny["Policy invalid: schema version mismatch"] if {
    input.action == "policy:validate"
    input.policy.schema_version != "1.0.0"
}

deny["Policy invalid: missing required fields"] if {
    input.action == "policy:validate"
    not policy_valid
}
