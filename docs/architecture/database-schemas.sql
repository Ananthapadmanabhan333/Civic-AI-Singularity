-- ============================================================================
-- CIVIC-AI SINGULARITY - Complete Database Schema
-- Platform: National-Scale Civic Infrastructure Management
-- Database: TimescaleDB + PostgreSQL 16 with pgvector
-- ============================================================================

-- Core schemas for the entire platform
CREATE SCHEMA IF NOT EXISTS civic_infrastructure;
CREATE SCHEMA IF NOT EXISTS civic_transportation;
CREATE SCHEMA IF NOT EXISTS civic_environment;
CREATE SCHEMA IF NOT EXISTS civic_governance;
CREATE SCHEMA IF NOT EXISTS civic_telemetry;
CREATE SCHEMA IF NOT EXISTS civic_agents;
CREATE SCHEMA IF NOT EXISTS civic_events;
CREATE SCHEMA IF NOT EXISTS civic_security;
CREATE SCHEMA IF NOT EXISTS civic_compliance;

-- ============================================================================
-- EXTENSIONS
-- ============================================================================
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_stat_statements";
CREATE EXTENSION IF NOT EXISTS "timescaledb";
CREATE EXTENSION IF NOT EXISTS "vector";

-- ============================================================================
-- INFRASTRUCTURE SCHEMA
-- ============================================================================

-- Infrastructure nodes (power substations, water plants, etc.)
CREATE TABLE civic_infrastructure.nodes (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    type VARCHAR(50) NOT NULL,
    name VARCHAR(200) NOT NULL,
    sector VARCHAR(50) NOT NULL,
    sub_sector VARCHAR(50),
    latitude DOUBLE PRECISION NOT NULL,
    longitude DOUBLE PRECISION NOT NULL,
    altitude DOUBLE PRECISION,
    region VARCHAR(50) NOT NULL,
    zone VARCHAR(50),
    jurisdiction JSONB,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    health DOUBLE PRECISION DEFAULT 1.0,
    capacity DOUBLE PRECISION,
    load DOUBLE PRECISION,
    efficiency DOUBLE PRECISION DEFAULT 1.0,
    metadata JSONB,
    tags JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT valid_status CHECK (status IN ('active', 'degraded', 'maintenance', 'offline', 'emergency', 'decommissioned')),
    CONSTRAINT valid_health CHECK (health >= 0 AND health <= 1)
);

-- Infrastructure edges (connections between nodes)
CREATE TABLE civic_infrastructure.edges (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    source_id UUID REFERENCES civic_infrastructure.nodes(id) ON DELETE CASCADE,
    target_id UUID REFERENCES civic_infrastructure.nodes(id) ON DELETE CASCADE,
    type VARCHAR(50) NOT NULL,
    capacity DOUBLE PRECISION,
    utilization DOUBLE PRECISION DEFAULT 0,
    latency DOUBLE PRECISION,
    bandwidth DOUBLE PRECISION,
    redundancy_level INTEGER DEFAULT 1,
    status VARCHAR(20) DEFAULT 'active',
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT valid_edge_status CHECK (status IN ('active', 'degraded', 'congested', 'failed', 'maintenance'))
);

-- Infrastructure health snapshots
CREATE TABLE civic_infrastructure.health_snapshots (
    time TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    sector VARCHAR(50) NOT NULL,
    region VARCHAR(50),
    overall_health DOUBLE PRECISION NOT NULL,
    component_count INTEGER,
    healthy_count INTEGER,
    degraded_count INTEGER,
    failed_count INTEGER,
    anomalies_detected INTEGER,
    resilience_score DOUBLE PRECISION,
    load_factor DOUBLE PRECISION,
    notes TEXT
);

SELECT create_hypertable('civic_infrastructure.health_snapshots', 'time', chunk_time_interval => INTERVAL '1 day');

-- Sensor registry
CREATE TABLE civic_infrastructure.sensors (
    id VARCHAR(100) PRIMARY KEY,
    type VARCHAR(50) NOT NULL,
    sub_type VARCHAR(50),
    model VARCHAR(100),
    manufacturer VARCHAR(100),
    firmware VARCHAR(50),
    protocol VARCHAR(20),
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    altitude DOUBLE PRECISION,
    sector VARCHAR(50),
    battery_level DOUBLE PRECISION,
    signal_strength DOUBLE PRECISION,
    sampling_rate INTEGER,
    accuracy DOUBLE PRECISION,
    precision DOUBLE PRECISION,
    calibration_params JSONB,
    status VARCHAR(20) DEFAULT 'online',
    last_calibration DATE,
    last_seen TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT valid_sensor_status CHECK (status IN ('online', 'offline', 'error', 'calibrating', 'decommissioned'))
);

-- Edge nodes
CREATE TABLE civic_infrastructure.edge_nodes (
    id VARCHAR(100) PRIMARY KEY,
    name VARCHAR(200),
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    altitude DOUBLE PRECISION,
    sector VARCHAR(50),
    region VARCHAR(50),
    compute_profile VARCHAR(20),
    cpu_model VARCHAR(100),
    cpu_cores INTEGER,
    cpu_usage DOUBLE PRECISION DEFAULT 0,
    memory_gb DOUBLE PRECISION,
    memory_usage DOUBLE PRECISION DEFAULT 0,
    storage_gb DOUBLE PRECISION,
    storage_usage DOUBLE PRECISION DEFAULT 0,
    temperature DOUBLE PRECISION,
    power_watts DOUBLE PRECISION,
    network_throughput DOUBLE PRECISION,
    uptime DOUBLE PRECISION DEFAULT 0,
    connected_sensors INTEGER DEFAULT 0,
    status VARCHAR(20) DEFAULT 'active',
    last_seen TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT valid_edge_status CHECK (status IN ('active', 'idle', 'overloaded', 'offline', 'maintenance'))
);

-- Digital twin entities
CREATE TABLE civic_infrastructure.digital_twins (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    entity_type VARCHAR(50) NOT NULL,
    name VARCHAR(200),
    sector VARCHAR(50),
    region VARCHAR(50),
    real_world_id VARCHAR(100),
    properties JSONB,
    position JSONB,
    rotation JSONB,
    health DOUBLE PRECISION DEFAULT 1.0,
    state JSONB,
    simulation_params JSONB,
    last_synced TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Infrastructure maintenance schedule
CREATE TABLE civic_infrastructure.maintenance_schedule (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    node_id UUID REFERENCES civic_infrastructure.nodes(id),
    maintenance_type VARCHAR(50) NOT NULL,
    description TEXT,
    scheduled_start TIMESTAMPTZ NOT NULL,
    scheduled_end TIMESTAMPTZ NOT NULL,
    actual_start TIMESTAMPTZ,
    actual_end TIMESTAMPTZ,
    assigned_team VARCHAR(100),
    priority INTEGER DEFAULT 3,
    status VARCHAR(20) DEFAULT 'scheduled',
    impact_assessment JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT valid_maintenance_status CHECK (status IN ('scheduled', 'in_progress', 'completed', 'cancelled', 'overdue'))
);

-- ============================================================================
-- TRANSPORTATION SCHEMA
-- ============================================================================

-- Traffic flow data
CREATE TABLE civic_transportation.traffic_flow (
    time TIMESTAMPTZ NOT NULL,
    road_id VARCHAR(100) NOT NULL,
    segment_id VARCHAR(100),
    direction VARCHAR(10),
    volume INTEGER,
    speed DOUBLE PRECISION,
    travel_time_seconds DOUBLE PRECISION,
    congestion_index DOUBLE PRECISION,
    occupancy DOUBLE PRECISION,
    density DOUBLE PRECISION,
    condition VARCHAR(20),
    weather_impact DOUBLE PRECISION,
    incident_nearby BOOLEAN DEFAULT false
);

SELECT create_hypertable('civic_transportation.traffic_flow', 'time', chunk_time_interval => INTERVAL '1 day');

-- Transportation signals
CREATE TABLE civic_transportation.signals (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    intersection_id VARCHAR(100) NOT NULL,
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    type VARCHAR(30),
    current_phase VARCHAR(20),
    cycle_length INTEGER,
    split_timing JSONB,
    offset INTEGER,
    optimization_score DOUBLE PRECISION,
    adaptive_mode BOOLEAN DEFAULT true,
    last_optimized TIMESTAMPTZ,
    controller_firmware VARCHAR(50),
    status VARCHAR(20) DEFAULT 'operational',
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Public transit data
CREATE TABLE civic_transportation.public_transit (
    time TIMESTAMPTZ NOT NULL,
    route_id VARCHAR(100) NOT NULL,
    vehicle_id VARCHAR(100),
    stop_id VARCHAR(100),
    direction VARCHAR(10),
    schedule_deviation_seconds INTEGER,
    passenger_count INTEGER,
    capacity_utilization DOUBLE PRECISION,
    speed DOUBLE PRECISION,
    location JSONB,
    status VARCHAR(20)
);

SELECT create_hypertable('civic_transportation.public_transit', 'time', chunk_time_interval => INTERVAL '1 day');

-- Road incidents
CREATE TABLE civic_transportation.incidents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    incident_type VARCHAR(50) NOT NULL,
    severity VARCHAR(20),
    latitude DOUBLE PRECISION,
    longitude DOUBLE PRECISION,
    road_id VARCHAR(100),
    description TEXT,
    lanes_affected INTEGER,
    estimated_duration_minutes INTEGER,
    traffic_impact DOUBLE PRECISION,
    reported_at TIMESTAMPTZ DEFAULT NOW(),
    resolved_at TIMESTAMPTZ,
    status VARCHAR(20) DEFAULT 'active'
);

-- ============================================================================
-- ENVIRONMENT SCHEMA
-- ============================================================================

-- Air quality readings
CREATE TABLE civic_environment.air_quality (
    time TIMESTAMPTZ NOT NULL,
    station_id VARCHAR(100) NOT NULL,
    aqi INTEGER,
    pm25 DOUBLE PRECISION,
    pm10 DOUBLE PRECISION,
    o3 DOUBLE PRECISION,
    no2 DOUBLE PRECISION,
    so2 DOUBLE PRECISION,
    co DOUBLE PRECISION,
    co2 DOUBLE PRECISION,
    voc DOUBLE PRECISION,
    category VARCHAR(50),
    health_recommendation TEXT
);

SELECT create_hypertable('civic_environment.air_quality', 'time', chunk_time_interval => INTERVAL '1 day');

-- Weather readings
CREATE TABLE civic_environment.weather (
    time TIMESTAMPTZ NOT NULL,
    station_id VARCHAR(100) NOT NULL,
    temperature DOUBLE PRECISION,
    feels_like DOUBLE PRECISION,
    humidity DOUBLE PRECISION,
    pressure DOUBLE PRECISION,
    wind_speed DOUBLE PRECISION,
    wind_direction DOUBLE PRECISION,
    wind_gust DOUBLE PRECISION,
    precipitation DOUBLE PRECISION,
    precipitation_type VARCHAR(20),
    cloud_cover DOUBLE PRECISION,
    visibility DOUBLE PRECISION,
    uv_index DOUBLE PRECISION,
    solar_radiation DOUBLE PRECISION,
    alert_status VARCHAR(20)
);

SELECT create_hypertable('civic_environment.weather', 'time', chunk_time_interval => INTERVAL '1 day');

-- Water quality readings
CREATE TABLE civic_environment.water_quality (
    time TIMESTAMPTZ NOT NULL,
    station_id VARCHAR(100) NOT NULL,
    ph DOUBLE PRECISION,
    turbidity DOUBLE PRECISION,
    dissolved_oxygen DOUBLE PRECISION,
    conductivity DOUBLE PRECISION,
    temperature DOUBLE PRECISION,
    nitrate DOUBLE PRECISION,
    phosphate DOUBLE PRECISION,
    e_coli DOUBLE PRECISION,
    total_dissolved_solids DOUBLE PRECISION,
    quality_index DOUBLE PRECISION,
    category VARCHAR(50)
);

SELECT create_hypertable('civic_environment.water_quality', 'time', chunk_time_interval => INTERVAL '1 day');

-- Environmental alerts
CREATE TABLE civic_environment.alerts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    alert_type VARCHAR(50) NOT NULL,
    severity VARCHAR(20) NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    affected_area JSONB,
    affected_population INTEGER,
    start_time TIMESTAMPTZ NOT NULL,
    end_time TIMESTAMPTZ,
    recommended_action TEXT,
    issued_by VARCHAR(100),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================================
-- GOVERNANCE SCHEMA
-- ============================================================================

-- Governance policies
CREATE TABLE civic_governance.policies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name VARCHAR(200) NOT NULL,
    code VARCHAR(50) UNIQUE NOT NULL,
    version INTEGER DEFAULT 1,
    description TEXT,
    sector VARCHAR(50),
    policy_type VARCHAR(30),
    jurisdiction JSONB,
    rules JSONB NOT NULL,
    conditions JSONB,
    status VARCHAR(20) DEFAULT 'draft',
    effective_from TIMESTAMPTZ,
    effective_to TIMESTAMPTZ,
    created_by VARCHAR(100),
    approved_by VARCHAR(100),
    impact_assessment JSONB,
    tags JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT valid_policy_status CHECK (status IN ('draft', 'review', 'active', 'suspended', 'archived'))
);

-- Policy versions (audit trail for policy changes)
CREATE TABLE civic_governance.policy_versions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    policy_id UUID REFERENCES civic_governance.policies(id),
    version INTEGER NOT NULL,
    rules JSONB NOT NULL,
    change_description TEXT,
    changed_by VARCHAR(100),
    changed_at TIMESTAMPTZ DEFAULT NOW()
);

-- Autonomous decisions log
CREATE TABLE civic_governance.autonomous_decisions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id VARCHAR(100) NOT NULL,
    decision_type VARCHAR(100) NOT NULL,
    action JSONB NOT NULL,
    reasoning TEXT,
    confidence DOUBLE PRECISION,
    status VARCHAR(20) DEFAULT 'pending',
    risk_score DOUBLE PRECISION,
    impact_assessment JSONB,
    policy_violations JSONB,
    human_review_required BOOLEAN DEFAULT false,
    reviewed_by VARCHAR(100),
    executed_at TIMESTAMPTZ,
    validated_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT valid_decision_status CHECK (status IN ('pending', 'approved', 'rejected', 'executed', 'failed', 'rolled_back'))
);

-- Audit trail (immutable)
CREATE TABLE civic_governance.audit_trail (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    action VARCHAR(100) NOT NULL,
    actor VARCHAR(200) NOT NULL,
    actor_type VARCHAR(50) NOT NULL,
    target VARCHAR(200),
    target_type VARCHAR(50),
    changes JSONB,
    timestamp TIMESTAMPTZ DEFAULT NOW(),
    ip_address INET,
    session_id VARCHAR(100),
    geo_location JSONB,
    user_agent TEXT,
    verified BOOLEAN DEFAULT false,
    hash VARCHAR(64),
    previous_hash VARCHAR(64),
    CONSTRAINT valid_actor_type CHECK (actor_type IN ('user', 'agent', 'system', 'emergency_responder', 'admin'))
);

-- Compliance reports
CREATE TABLE civic_compliance.reports (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    report_type VARCHAR(50) NOT NULL,
    title VARCHAR(200) NOT NULL,
    description TEXT,
    scope JSONB,
    findings JSONB,
    violations JSONB,
    recommendations JSONB,
    status VARCHAR(20) DEFAULT 'draft',
    generated_by VARCHAR(100),
    reviewed_by VARCHAR(100),
    generated_at TIMESTAMPTZ DEFAULT NOW(),
    reviewed_at TIMESTAMPTZ,
    period_start DATE,
    period_end DATE
);

-- ============================================================================
-- AGENTS SCHEMA
-- ============================================================================

-- Agent state and memory
CREATE TABLE civic_agents.agents (
    id VARCHAR(100) PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    role VARCHAR(100) NOT NULL,
    agent_type VARCHAR(50),
    status VARCHAR(20) DEFAULT 'idle',
    capabilities JSONB,
    jurisdiction JSONB,
    model_name VARCHAR(100),
    model_version VARCHAR(50),
    configuration JSONB,
    uptime DOUBLE PRECISION DEFAULT 0,
    decisions_made INTEGER DEFAULT 0,
    confidence DOUBLE PRECISION DEFAULT 0.5,
    accuracy DOUBLE PRECISION DEFAULT 1.0,
    last_active TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT valid_agent_status CHECK (status IN ('idle', 'active', 'busy', 'error', 'sleeping', 'deactivated'))
);

-- Agent memory (with pgvector embeddings)
CREATE TABLE civic_agents.memory (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id VARCHAR(100) REFERENCES civic_agents.agents(id) ON DELETE CASCADE,
    memory_type VARCHAR(20) NOT NULL,
    content TEXT NOT NULL,
    summary TEXT,
    embedding VECTOR(384),
    importance DOUBLE PRECISION DEFAULT 0.5,
    emotional_valence DOUBLE PRECISION DEFAULT 0,
    ttl INTEGER DEFAULT 86400,
    access_count INTEGER DEFAULT 0,
    last_accessed TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ,
    CONSTRAINT valid_memory_type CHECK (memory_type IN ('episodic', 'semantic', 'procedural', 'working', 'reflective'))
);

-- Agent-to-agent messages
CREATE TABLE civic_agents.messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    from_agent VARCHAR(100) NOT NULL,
    to_agent VARCHAR(100) NOT NULL,
    message_type VARCHAR(20) NOT NULL,
    content JSONB NOT NULL,
    priority INTEGER DEFAULT 1,
    requires_response BOOLEAN DEFAULT false,
    response_to UUID,
    conversation_id VARCHAR(100),
    delivered_at TIMESTAMPTZ,
    read_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Agent learning data
CREATE TABLE civic_agents.learning_data (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    agent_id VARCHAR(100) REFERENCES civic_agents.agents(id),
    learning_type VARCHAR(50) NOT NULL,
    input_data JSONB,
    output_data JSONB,
    reward DOUBLE PRECISION,
    episode_id VARCHAR(100),
    model_snapshot_id VARCHAR(100),
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Agent performance metrics
CREATE TABLE civic_agents.performance_metrics (
    time TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    agent_id VARCHAR(100) NOT NULL,
    decisions_per_hour DOUBLE PRECISION,
    avg_confidence DOUBLE PRECISION,
    avg_latency_ms DOUBLE PRECISION,
    accuracy DOUBLE PRECISION,
    tasks_completed INTEGER,
    tasks_failed INTEGER,
    resource_usage JSONB
);

SELECT create_hypertable('civic_agents.performance_metrics', 'time', chunk_time_interval => INTERVAL '1 day');

-- ============================================================================
-- TELEMETRY SCHEMA
-- ============================================================================

-- Telemetry time-series (primary metrics store)
CREATE TABLE civic_telemetry.metrics (
    time TIMESTAMPTZ NOT NULL,
    source_id VARCHAR(100) NOT NULL,
    source_type VARCHAR(50) NOT NULL,
    metric_name VARCHAR(100) NOT NULL,
    metric_value DOUBLE PRECISION NOT NULL,
    unit VARCHAR(20),
    tags JSONB,
    quality DOUBLE PRECISION DEFAULT 1.0,
    anomaly_score DOUBLE PRECISION DEFAULT 0
);

SELECT create_hypertable('civic_telemetry.metrics', 'time', chunk_time_interval => INTERVAL '1 day');

-- Telemetry metadata
CREATE TABLE civic_telemetry.metric_definitions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    metric_name VARCHAR(100) NOT NULL,
    display_name VARCHAR(200),
    description TEXT,
    unit VARCHAR(20),
    data_type VARCHAR(20),
    source_types TEXT[],
    aggregation_method VARCHAR(20),
    default_interval INTEGER,
    retention_days INTEGER DEFAULT 90,
    alert_threshold_high DOUBLE PRECISION,
    alert_threshold_low DOUBLE PRECISION,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================================
-- EVENTS SCHEMA (Event Sourcing)
-- ============================================================================

-- Event store for event sourcing
CREATE TABLE civic_events.event_store (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    stream_id VARCHAR(100) NOT NULL,
    stream_version INTEGER NOT NULL,
    event_type VARCHAR(100) NOT NULL,
    event_data JSONB NOT NULL,
    metadata JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(stream_id, stream_version)
);

-- Event subscriptions
CREATE TABLE civic_events.subscriptions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    subscriber_id VARCHAR(100) NOT NULL,
    event_types TEXT[] NOT NULL,
    filter_conditions JSONB,
    callback_url VARCHAR(500),
    callback_method VARCHAR(10) DEFAULT 'POST',
    active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Failed event deliveries
CREATE TABLE civic_events.dead_letter_queue (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    event_id UUID REFERENCES civic_events.event_store(id),
    subscriber_id VARCHAR(100),
    failure_reason TEXT,
    retry_count INTEGER DEFAULT 0,
    last_attempt TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============================================================================
-- SECURITY SCHEMA
-- ============================================================================

-- Access control policies (backing for OPA)
CREATE TABLE civic_security.access_policies (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    policy_name VARCHAR(100) NOT NULL,
    policy_type VARCHAR(30) NOT NULL,
    roles TEXT[] NOT NULL,
    resources TEXT[] NOT NULL,
    actions TEXT[] NOT NULL,
    conditions JSONB,
    effect VARCHAR(10) NOT NULL,
    priority INTEGER DEFAULT 100,
    active BOOLEAN DEFAULT true,
    created_by VARCHAR(100),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Session tracking
CREATE TABLE civic_security.sessions (
    id VARCHAR(100) PRIMARY KEY,
    user_id VARCHAR(100) NOT NULL,
    role VARCHAR(50) NOT NULL,
    ip_address INET,
    user_agent TEXT,
    started_at TIMESTAMPTZ DEFAULT NOW(),
    last_activity TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ NOT NULL,
    mfa_verified BOOLEAN DEFAULT false,
    emergency_session BOOLEAN DEFAULT false,
    metadata JSONB
);

-- API keys
CREATE TABLE civic_security.api_keys (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    key_hash VARCHAR(64) NOT NULL,
    key_prefix VARCHAR(10) NOT NULL,
    name VARCHAR(100),
    owner_id VARCHAR(100) NOT NULL,
    owner_type VARCHAR(20) NOT NULL,
    roles TEXT[] NOT NULL,
    permissions JSONB,
    rate_limit INTEGER DEFAULT 1000,
    allowed_ips INET[],
    expires_at TIMESTAMPTZ,
    last_used TIMESTAMPTZ,
    active BOOLEAN DEFAULT true,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Encryption key registry
CREATE TABLE civic_security.encryption_keys (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    key_id VARCHAR(100) UNIQUE NOT NULL,
    key_type VARCHAR(20) NOT NULL,
    algorithm VARCHAR(30) NOT NULL,
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    rotated_at TIMESTAMPTZ,
    expires_at TIMESTAMPTZ,
    CONSTRAINT valid_key_status CHECK (status IN ('pre_active', 'active', 'deactivated', 'compromised', 'destroyed'))
);

-- ============================================================================
-- INDEXES
-- ============================================================================

-- Telemetry indexes
CREATE INDEX idx_telemetry_time ON civic_telemetry.metrics (time DESC);
CREATE INDEX idx_telemetry_source ON civic_telemetry.metrics (source_id, metric_name);
CREATE INDEX idx_telemetry_metric_time ON civic_telemetry.metrics (metric_name, time DESC);
CREATE INDEX idx_telemetry_tags ON civic_telemetry.metrics USING GIN (tags);

-- Health snapshot indexes
CREATE INDEX idx_health_sector_time ON civic_infrastructure.health_snapshots (sector, time DESC);
CREATE INDEX idx_health_region_time ON civic_infrastructure.health_snapshots (region, time DESC);

-- Infrastructure indexes
CREATE INDEX idx_nodes_sector ON civic_infrastructure.nodes (sector, status);
CREATE INDEX idx_nodes_region ON civic_infrastructure.nodes (region, status);
CREATE INDEX idx_nodes_location ON civic_infrastructure.nodes (latitude, longitude);
CREATE INDEX idx_edges_source ON civic_infrastructure.edges (source_id);
CREATE INDEX idx_edges_target ON civic_infrastructure.edges (target_id);
CREATE INDEX idx_sensors_type ON civic_infrastructure.sensors (type, status);
CREATE INDEX idx_sensors_last_seen ON civic_infrastructure.sensors (last_seen);
CREATE INDEX idx_edge_nodes_sector ON civic_infrastructure.edge_nodes (sector, status);
CREATE INDEX idx_digital_twins_type ON civic_infrastructure.digital_twins (entity_type, sector);

-- Transportation indexes
CREATE INDEX idx_traffic_time ON civic_transportation.traffic_flow (time DESC);
CREATE INDEX idx_traffic_road_time ON civic_transportation.traffic_flow (road_id, time DESC);
CREATE INDEX idx_traffic_congestion ON civic_transportation.traffic_flow (congestion_index DESC);
CREATE INDEX idx_signals_intersection ON civic_transportation.signals (intersection_id);
CREATE INDEX idx_transit_route_time ON civic_transportation.public_transit (route_id, time DESC);

-- Environment indexes
CREATE INDEX idx_environment_air_time ON civic_environment.air_quality (time DESC);
CREATE INDEX idx_environment_air_station ON civic_environment.air_quality (station_id, time DESC);
CREATE INDEX idx_environment_weather_time ON civic_environment.weather (time DESC);
CREATE INDEX idx_environment_water_time ON civic_environment.water_quality (time DESC);
CREATE INDEX idx_environment_alerts_severity ON civic_environment.alerts (severity, start_time);

-- Governance indexes
CREATE INDEX idx_policies_code ON civic_governance.policies (code);
CREATE INDEX idx_policies_status ON civic_governance.policies (status, effective_from);
CREATE INDEX idx_policies_sector ON civic_governance.policies (sector, status);
CREATE INDEX idx_decisions_agent ON civic_governance.autonomous_decisions (agent_id, created_at DESC);
CREATE INDEX idx_decisions_status ON civic_governance.autonomous_decisions (status);
CREATE INDEX idx_decisions_type ON civic_governance.autonomous_decisions (decision_type, created_at DESC);

-- Audit indexes
CREATE INDEX idx_audit_timestamp ON civic_governance.audit_trail (timestamp DESC);
CREATE INDEX idx_audit_actor ON civic_governance.audit_trail (actor, timestamp DESC);
CREATE INDEX idx_audit_action ON civic_governance.audit_trail (action, timestamp DESC);
CREATE INDEX idx_audit_actor_type ON civic_governance.audit_trail (actor_type, timestamp DESC);

-- Agent indexes
CREATE INDEX idx_agent_status ON civic_agents.agents (status);
CREATE INDEX idx_agent_role ON civic_agents.agents (role, status);
CREATE INDEX idx_agent_last_active ON civic_agents.agents (last_active);
CREATE INDEX idx_memory_agent ON civic_agents.memory (agent_id, importance DESC);
CREATE INDEX idx_memory_type ON civic_agents.memory (agent_id, memory_type);
CREATE INDEX idx_memory_embedding ON civic_agents.memory USING ivfflat (embedding vector_cosine_ops) WITH (lists = 100);
CREATE INDEX idx_messages_from ON civic_agents.messages (from_agent, created_at DESC);
CREATE INDEX idx_messages_to ON civic_agents.messages (to_agent, created_at DESC);
CREATE INDEX idx_messages_conversation ON civic_agents.messages (conversation_id);

-- Event indexes
CREATE INDEX idx_events_stream ON civic_events.event_store (stream_id, stream_version);
CREATE INDEX idx_events_type ON civic_events.event_store (event_type, created_at DESC);
CREATE INDEX idx_events_created ON civic_events.event_store (created_at DESC);

-- Security indexes
CREATE INDEX idx_sessions_user ON civic_security.sessions (user_id);
CREATE INDEX idx_sessions_expires ON civic_security.sessions (expires_at);
CREATE INDEX idx_api_keys_prefix ON civic_security.api_keys (key_prefix);
CREATE INDEX idx_api_keys_owner ON civic_security.api_keys (owner_id);
CREATE INDEX idx_encryption_keys_status ON civic_security.encryption_keys (status);

-- Compliance indexes
CREATE INDEX idx_compliance_type ON civic_compliance.reports (report_type, generated_at DESC);

-- ============================================================================
-- CONTINUOUS AGGREGATES (TimescaleDB)
-- ============================================================================

-- Hourly telemetry aggregates
CREATE MATERIALIZED VIEW civic_telemetry.metrics_hourly
WITH (timescaledb.continuous) AS
SELECT
    time_bucket('1 hour', time) AS bucket,
    source_id,
    metric_name,
    AVG(metric_value) AS avg_value,
    MAX(metric_value) AS max_value,
    MIN(metric_value) AS min_value,
    STDDEV(metric_value) AS stddev_value,
    PERCENTILE_CONT(0.95) WITHIN GROUP (ORDER BY metric_value) AS p95_value,
    COUNT(*) AS sample_count
FROM civic_telemetry.metrics
GROUP BY bucket, source_id, metric_name
WITH NO DATA;

-- Daily health aggregates
CREATE MATERIALIZED VIEW civic_infrastructure.health_daily
WITH (timescaledb.continuous) AS
SELECT
    time_bucket('1 day', time) AS bucket,
    sector,
    AVG(overall_health) AS avg_health,
    MAX(overall_health) AS max_health,
    MIN(overall_health) AS min_health,
    AVG(resilience_score) AS avg_resilience,
    SUM(anomalies_detected) AS total_anomalies
FROM civic_infrastructure.health_snapshots
GROUP BY bucket, sector
WITH NO DATA;

-- ============================================================================
-- TRIGGER FUNCTIONS
-- ============================================================================

-- Auto-update updated_at column
CREATE OR REPLACE FUNCTION civic_common.update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_nodes_updated_at
    BEFORE UPDATE ON civic_infrastructure.nodes
    FOR EACH ROW EXECUTE FUNCTION civic_common.update_updated_at();

CREATE TRIGGER trg_policies_updated_at
    BEFORE UPDATE ON civic_governance.policies
    FOR EACH ROW EXECUTE FUNCTION civic_common.update_updated_at();

CREATE TRIGGER trg_digital_twins_updated_at
    BEFORE UPDATE ON civic_infrastructure.digital_twins
    FOR EACH ROW EXECUTE FUNCTION civic_common.update_updated_at();

-- Audit trail hash chaining (blockchain-style integrity)
CREATE OR REPLACE FUNCTION civic_governance.chain_audit_hash()
RETURNS TRIGGER AS $$
DECLARE
    prev_hash VARCHAR(64);
BEGIN
    SELECT hash INTO prev_hash
    FROM civic_governance.audit_trail
    ORDER BY timestamp DESC, id DESC
    LIMIT 1;

    NEW.previous_hash = prev_hash;
    NEW.hash = encode(
        sha256(
            (NEW.action || NEW.actor || NEW.target || NEW.timestamp::text || COALESCE(NEW.previous_hash, ''))::bytea
        ),
        'hex'
    );
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_audit_hash_chain
    BEFORE INSERT ON civic_governance.audit_trail
    FOR EACH ROW EXECUTE FUNCTION civic_governance.chain_audit_hash();

-- ============================================================================
-- RETENTION POLICIES
-- ============================================================================

-- Raw telemetry: 90 days
SELECT add_retention_policy('civic_telemetry.metrics', INTERVAL '90 days');

-- Traffic flow: 30 days
SELECT add_retention_policy('civic_transportation.traffic_flow', INTERVAL '30 days');

-- Air quality: 365 days
SELECT add_retention_policy('civic_environment.air_quality', INTERVAL '365 days');

-- Weather: 365 days
SELECT add_retention_policy('civic_environment.weather', INTERVAL '365 days');

-- Health snapshots: 365 days
SELECT add_retention_policy('civic_infrastructure.health_snapshots', INTERVAL '365 days');

-- Agent performance: 180 days
SELECT add_retention_policy('civic_agents.performance_metrics', INTERVAL '180 days');

-- ============================================================================
-- COMMENTS
-- ============================================================================

COMMENT ON TABLE civic_infrastructure.nodes IS 'Core infrastructure nodes representing power substations, water treatment plants, telecom towers, and other civic assets';
COMMENT ON TABLE civic_infrastructure.edges IS 'Connections between infrastructure nodes representing power lines, water pipes, network cables, etc.';
COMMENT ON TABLE civic_infrastructure.health_snapshots IS 'Periodic snapshots of infrastructure health by sector for trend analysis';
COMMENT ON TABLE civic_infrastructure.sensors IS 'Registry of all IoT sensors deployed across the civic infrastructure';
COMMENT ON TABLE civic_infrastructure.edge_nodes IS 'Edge computing nodes deployed at the network edge for low-latency processing';
COMMENT ON TABLE civic_infrastructure.digital_twins IS 'Digital twin representations of physical civic assets and systems';
COMMENT ON TABLE civic_transportation.traffic_flow IS 'Real-time traffic flow measurements from road sensors and cameras';
COMMENT ON TABLE civic_transportation.signals IS 'Traffic signal controllers with timing and optimization data';
COMMENT ON TABLE civic_environment.air_quality IS 'Real-time air quality readings from environmental monitoring stations';
COMMENT ON TABLE civic_environment.weather IS 'Real-time weather data from meteorological stations';
COMMENT ON TABLE civic_governance.policies IS 'Governance policies with versioning, rules, and jurisdiction data';
COMMENT ON TABLE civic_governance.autonomous_decisions IS 'Immutable log of all autonomous decisions made by AI agents';
COMMENT ON TABLE civic_governance.audit_trail IS 'Blockchain-style immutable audit trail with hash chaining';
COMMENT ON TABLE civic_agents.agents IS 'AI agent registry with capabilities, jurisdiction, and performance tracking';
COMMENT ON TABLE civic_agents.memory IS 'Vector-enhanced agent memory store supporting semantic search and recall';
COMMENT ON TABLE civic_telemetry.metrics IS 'Primary time-series telemetry store for all platform metrics';
COMMENT ON TABLE civic_events.event_store IS 'Event sourcing store for all platform events with stream versioning';
COMMENT ON TABLE civic_security.encryption_keys IS 'Registry of encryption keys with lifecycle state tracking';
