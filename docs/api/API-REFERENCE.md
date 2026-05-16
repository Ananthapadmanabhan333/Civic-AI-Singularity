# CIVIC-AI SINGULARITY — API Reference

> **Version:** 1.0.0  
> **Base URL:** `https://api.civic-ai.singularity/v1`  
> **Classification:** INTERNAL

---

## Authentication

All API requests require a valid JWT token in the `Authorization: Bearer <token>` header. Tokens are obtained via the Auth Service.

**Headers:**
- `Authorization: Bearer <jwt_token>`
- `X-Session-ID: <uuid>` (optional, for audit tracing)
- `X-Civic-Scope: <role>` (set by API gateway)
- `X-Civic-Sector: <sector>` (optional, for context)
- `X-Civic-Region: <region>` (optional, for routing)

**Rate Limiting:**
- Citizen: 60 req/min
- Operator: 300 req/min
- Analyst: 120 req/min
- Administrator: 600 req/min
- Emergency Responder: 1000 req/min
- System Agent: 500 req/min

---

## 1. Infrastructure Service

`Base: /api/v1/infrastructure`

### List Nodes
```http
GET /api/v1/infrastructure/nodes
```

**Query Parameters:**
| Param | Type | Description |
|-------|------|-------------|
| sector | string | Filter by sector (power, water, telecom, etc.) |
| status | string | Filter by status (active, degraded, offline) |
| region | string | Filter by region |
| type | string | Filter by node type |
| page | int | Page number (default: 1) |
| limit | int | Items per page (default: 50, max: 200) |

**Response:**
```json
{
  "data": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "type": "power_substation",
      "name": "Substation Alpha-7",
      "sector": "power",
      "latitude": 40.7128,
      "longitude": -74.0060,
      "status": "active",
      "health": 0.97,
      "capacity": 500.0,
      "load": 342.1,
      "metadata": {
        "voltage": "138kV",
        "feeders": 4,
        "backup_generator": true
      },
      "created_at": "2026-01-15T08:00:00Z",
      "updated_at": "2026-05-16T12:30:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 50,
    "total": 1250,
    "total_pages": 25
  }
}
```

### Get Node Details
```http
GET /api/v1/infrastructure/nodes/{node_id}
```

**Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "type": "power_substation",
  "name": "Substation Alpha-7",
  "sector": "power",
  "sub_sector": "distribution",
  "latitude": 40.7128,
  "longitude": -74.0060,
  "altitude": 10.5,
  "region": "us-east-1",
  "zone": "nyc-metro",
  "jurisdiction": {"city": "New York", "state": "NY", "country": "US"},
  "status": "active",
  "health": 0.97,
  "capacity": 500.0,
  "load": 342.1,
  "efficiency": 0.94,
  "metadata": {"voltage": "138kV", "feeders": 4, "backup_generator": true, "manufacturer": "Siemens", "install_date": "2020-03-15"},
  "connected_edges": 12,
  "connected_sensors": 8,
  "created_at": "2026-01-15T08:00:00Z",
  "updated_at": "2026-05-16T12:30:00Z"
}
```

### Update Node Status
```http
PATCH /api/v1/infrastructure/nodes/{node_id}
```

**Request:**
```json
{
  "status": "maintenance",
  "reason": "Scheduled transformer inspection",
  "maintenance_window": {
    "start": "2026-05-17T02:00:00Z",
    "end": "2026-05-17T06:00:00Z"
  }
}
```

**Response:**
```json
{
  "id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "maintenance",
  "updated_at": "2026-05-16T14:00:00Z",
  "estimated_downtime_minutes": 240
}
```

### List Edges
```http
GET /api/v1/infrastructure/edges
```

**Query Parameters:** source_id, target_id, type, status, page, limit

**Response:**
```json
{
  "data": [
    {
      "id": "660e8400-e29b-41d4-a716-446655440001",
      "source_id": "550e8400-e29b-41d4-a716-446655440000",
      "target_id": "550e8400-e29b-41d4-a716-446655440002",
      "type": "power_line",
      "capacity": 200.0,
      "utilization": 0.65,
      "latency": null,
      "status": "active",
      "metadata": {"voltage": "138kV", "length_km": 12.5, "conductor_type": "ACSR"}
    }
  ],
  "pagination": {"page": 1, "limit": 50, "total": 3400}
}
```

### Get Infrastructure Health
```http
GET /api/v1/infrastructure/health
```

**Query Parameters:** sector, region, time_range (1h, 24h, 7d, 30d)

**Response:**
```json
{
  "sector": "power",
  "region": "us-east-1",
  "overall_health": 0.94,
  "component_count": 450,
  "healthy_count": 423,
  "degraded_count": 22,
  "failed_count": 5,
  "anomalies_detected": 3,
  "resilience_score": 0.87,
  "trend": "stable",
  "timestamp": "2026-05-16T14:00:00Z"
}
```

### List Sensors
```http
GET /api/v1/infrastructure/sensors
```

**Query Parameters:** type, status, sector, page, limit

**Response:**
```json
{
  "data": [
    {
      "id": "sensor-nyc-aq-001",
      "type": "air_quality",
      "model": "AQM-65",
      "firmware": "v2.4.1",
      "protocol": "MQTT",
      "latitude": 40.7580,
      "longitude": -73.9855,
      "battery_level": 0.85,
      "signal_strength": 0.92,
      "sampling_rate": 60,
      "status": "online",
      "last_seen": "2026-05-16T13:59:00Z"
    }
  ],
  "pagination": {"page": 1, "limit": 50, "total": 12500}
}
```

---

## 2. Transportation Service

`Base: /api/v1/transportation`

### Get Traffic Flow
```http
GET /api/v1/transportation/traffic
```

**Query Parameters:**
| Param | Type | Description |
|-------|------|-------------|
| road_id | string | Specific road ID |
| sector | string | Zone/district filter |
| congestion_min | float | Minimum congestion threshold |
| time_range | string | 1h, 24h, 7d |
| page | int | Page number |
| limit | int | Items per page |

**Response:**
```json
{
  "data": [
    {
      "time": "2026-05-16T14:00:00Z",
      "road_id": "I-95-N-001",
      "segment_id": "I-95-N-001-S3",
      "direction": "northbound",
      "volume": 2450,
      "speed": 42.5,
      "travel_time_seconds": 420,
      "congestion_index": 0.72,
      "occupancy": 0.65,
      "condition": "moderate",
      "weather_impact": 0.1,
      "incident_nearby": false
    }
  ],
  "pagination": {"page": 1, "limit": 50, "total": 8500}
}
```

### Get Traffic Signals
```http
GET /api/v1/transportation/signals
```

**Response:**
```json
{
  "data": [
    {
      "id": "sig-nyc-0500",
      "intersection_id": "5th-42nd",
      "latitude": 40.7549,
      "longitude": -73.9840,
      "current_phase": "green_ns",
      "cycle_length": 120,
      "split_timing": {"ns_green": 55, "ew_green": 60, "all_red": 5},
      "optimization_score": 0.88,
      "adaptive_mode": true,
      "last_optimized": "2026-05-16T13:55:00Z",
      "status": "operational"
    }
  ]
}
```

### Optimize Signal Timing
```http
POST /api/v1/transportation/signals/{signal_id}/optimize
```

**Request:**
```json
{
  "mode": "adaptive",
  "parameters": {
    "target_congestion": 0.5,
    "pedestrian_priority": false,
    "emergency_vehicle_preemption": true
  }
}
```

**Response:**
```json
{
  "signal_id": "sig-nyc-0500",
  "previous_score": 0.72,
  "new_score": 0.88,
  "adjustments": {"northbound_green": "+5s", "southbound_green": "+5s", "ew_green": "-10s"},
  "expected_impact": {"delay_reduction_pct": 12.5, "congestion_reduction_pct": 8.3},
  "optimized_at": "2026-05-16T13:55:00Z"
}
```

### Report Traffic Incident
```http
POST /api/v1/transportation/incidents
```

**Request:**
```json
{
  "incident_type": "accident",
  "severity": "high",
  "latitude": 40.7580,
  "longitude": -73.9855,
  "road_id": "I-95-N-001",
  "description": "Multi-vehicle collision, 2 lanes blocked",
  "lanes_affected": 2,
  "estimated_duration_minutes": 45,
  "reported_by": "citizen-001"
}
```

**Response:**
```json
{
  "id": "inc-a1b2c3d4",
  "status": "active",
  "reported_at": "2026-05-16T14:02:00Z",
  "traffic_impact": 0.85,
  "reroute_suggested": true,
  "affected_roads": ["I-95-N-001", "I-95-N-002", "Broadway-S-010"],
  "eta_clearance": "2026-05-16T14:47:00Z"
}
```

---

## 3. Environment Service

`Base: /api/v1/environment`

### Get Air Quality
```http
GET /api/v1/environment/air-quality
```

**Query Parameters:** station_id, time_range, page, limit

**Response:**
```json
{
  "data": [
    {
      "time": "2026-05-16T14:00:00Z",
      "station_id": "aq-station-nyc-001",
      "aqi": 45,
      "pm25": 8.2,
      "pm10": 15.1,
      "o3": 0.032,
      "no2": 0.018,
      "so2": 0.002,
      "co": 0.3,
      "category": "good",
      "health_recommendation": "Air quality is satisfactory, no health risk."
    }
  ]
}
```

### Get Weather
```http
GET /api/v1/environment/weather
```

**Query Parameters:** station_id, time_range, page, limit

**Response:**
```json
{
  "data": [
    {
      "time": "2026-05-16T14:00:00Z",
      "station_id": "wx-station-nyc-001",
      "temperature": 22.5,
      "feels_like": 21.8,
      "humidity": 45.0,
      "pressure": 1013.2,
      "wind_speed": 12.6,
      "wind_direction": 225.0,
      "precipitation": 0.0,
      "uv_index": 6.2,
      "alert_status": "none"
    }
  ]
}
```

### Get Environmental Alerts
```http
GET /api/v1/environment/alerts
```

**Query Parameters:** severity, alert_type, active_only, page, limit

**Response:**
```json
{
  "data": [
    {
      "id": "alert-env-abc123",
      "alert_type": "heat_wave",
      "severity": "warning",
      "title": "Excessive Heat Warning - NYC Metro",
      "description": "Heat index expected to exceed 105°F from 12:00-18:00",
      "affected_area": {"type": "Polygon", "coordinates": [[...]]},
      "affected_population": 8500000,
      "start_time": "2026-05-16T12:00:00Z",
      "end_time": "2026-05-16T18:00:00Z",
      "recommended_action": "Stay hydrated, avoid outdoor activity, check on vulnerable neighbors",
      "issued_by": "civic-ai-weather-agent"
    }
  ]
}
```

---

## 4. Governance Service

`Base: /api/v1/governance`

### List Policies
```http
GET /api/v1/governance/policies
```

**Query Parameters:** sector, status, code, page, limit

**Response:**
```json
{
  "data": [
    {
      "id": "pol-001",
      "name": "Emergency Traffic Protocol Alpha",
      "code": "EMERG-TRAF-001",
      "version": 3,
      "sector": "transportation",
      "status": "active",
      "effective_from": "2026-01-01T00:00:00Z",
      "effective_to": null,
      "description": "Protocol for automatic traffic rerouting during emergencies",
      "jurisdiction": {"region": "national", "sectors": ["transportation", "emergency"]}
    }
  ]
}
```

### Get Policy Details
```http
GET /api/v1/governance/policies/{policy_id}
```

**Response:**
```json
{
  "id": "pol-001",
  "name": "Emergency Traffic Protocol Alpha",
  "code": "EMERG-TRAF-001",
  "version": 3,
  "description": "Protocol for automatic traffic rerouting during emergencies",
  "sector": "transportation",
  "policy_type": "operational",
  "jurisdiction": {"region": "national", "sectors": ["transportation", "emergency"]},
  "rules": {
    "conditions": [
      {"if": "emergency.active == true", "then": "traffic.reroute_all()"},
      {"if": "emergency.severity >= 4", "then": "signals.emergency_mode()"}
    ],
    "constraints": [
      "emergency_vehicles_priority",
      "pedestrian_safety_maintained"
    ]
  },
  "status": "active",
  "effective_from": "2026-01-01T00:00:00Z",
  "created_by": "admin-001",
  "approved_by": "admin-002",
  "impact_assessment": {
    "estimated_affected_population": 12000000,
    "risk_level": "low",
    "mitigation_measures": ["public_notification", "alternative_routes"]
  },
  "versions": [{"version": 1, "changed_at": "2025-11-01T08:00:00Z"}, {"version": 3, "changed_at": "2026-04-15T10:30:00Z"}],
  "created_at": "2025-11-01T08:00:00Z",
  "updated_at": "2026-04-15T10:30:00Z"
}
```

### List Autonomous Decisions
```http
GET /api/v1/governance/decisions
```

**Query Parameters:** agent_id, decision_type, status, time_range, page, limit

**Response:**
```json
{
  "data": [
    {
      "id": "dec-001",
      "agent_id": "agent-traffic-001",
      "decision_type": "signal_optimization",
      "action": {"signal_id": "sig-nyc-0500", "new_timing": {"ns_green": 55, "ew_green": 60}},
      "reasoning": "Congestion detected on northbound approach. Adjusted split to reduce queue length.",
      "confidence": 0.92,
      "status": "executed",
      "risk_score": 0.15,
      "impact_assessment": {"expected_delay_reduction_pct": 12.5},
      "executed_at": "2026-05-16T13:55:00Z",
      "created_at": "2026-05-16T13:54:30Z"
    }
  ]
}
```

### Get Audit Trail
```http
GET /api/v1/governance/audit
```

**Query Parameters:** actor, action, target, time_range, actor_type, page, limit

**Response:**
```json
{
  "data": [
    {
      "id": "audit-001",
      "action": "policy.update",
      "actor": "admin-002",
      "actor_type": "admin",
      "target": "pol-001",
      "target_type": "policy",
      "changes": {"version": {"old": 2, "new": 3}, "rules": {"old": "...", "new": "..."}},
      "timestamp": "2026-04-15T10:30:00Z",
      "ip_address": "10.0.12.45",
      "session_id": "sess-abc123",
      "geo_location": {"city": "New York", "region": "NY"},
      "verified": true,
      "hash": "a1b2c3d4e5f6...",
      "previous_hash": "9f8e7d6c5b4a..."
    }
  ],
  "pagination": {"page": 1, "limit": 50, "total": 1542000}
}
```

---

## 5. Agent Service

`Base: /api/v1/agents`

### List Agents
```http
GET /api/v1/agents
```

**Query Parameters:** role, status, sector, page, limit

**Response:**
```json
{
  "data": [
    {
      "id": "agent-traffic-001",
      "name": "Traffic Optimizer NYC-1",
      "role": "traffic_optimizer",
      "agent_type": "reinforcement_learning",
      "status": "active",
      "capabilities": ["signal_optimization", "congestion_prediction", "incident_response"],
      "jurisdiction": {"region": "us-east-1", "sectors": ["transportation"], "city": "New York"},
      "model_version": "rl-v3.2.1",
      "uptime": 1452000,
      "decisions_made": 84721,
      "confidence": 0.91,
      "accuracy": 0.94,
      "last_active": "2026-05-16T14:00:00Z"
    }
  ],
  "pagination": {"page": 1, "limit": 50, "total": 834}
}
```

### Get Agent Memory
```http
GET /api/v1/agents/{agent_id}/memory
```

**Query Parameters:** memory_type, importance_min, limit

**Response:**
```json
{
  "data": [
    {
      "id": "mem-001",
      "agent_id": "agent-traffic-001",
      "memory_type": "episodic",
      "content": "On 2026-05-15 at 08:30, heavy congestion was detected on I-95 due to a concert at Madison Square Garden. Adaptive signal timing reduced average delay by 18%.",
      "summary": "Concert congestion event at MSG, successful mitigation",
      "importance": 0.85,
      "access_count": 12,
      "created_at": "2026-05-15T08:35:00Z",
      "expires_at": null
    }
  ]
}
```

### Send Agent Message
```http
POST /api/v1/agents/messages
```

**Request:**
```json
{
  "to_agent": "agent-power-002",
  "message_type": "coordination",
  "content": {
    "type": "load_shift_request",
    "expected_load_kw": 1500,
    "start_time": "2026-05-16T15:00:00Z",
    "duration_minutes": 120,
    "reason": "Peak demand reduction"
  },
  "priority": 3,
  "requires_response": true
}
```

**Response:**
```json
{
  "id": "msg-001",
  "from_agent": "agent-traffic-001",
  "to_agent": "agent-power-002",
  "status": "delivered",
  "created_at": "2026-05-16T14:30:00Z"
}
```

---

## 6. Emergency Service

`Base: /api/v1/emergency`

### Declare Emergency
```http
POST /api/v1/emergency/declare
```

**Request:**
```json
{
  "emergency_type": "natural_disaster",
  "severity_level": 4,
  "affected_sectors": ["power", "transportation", "telecommunications"],
  "affected_region": "us-east-1",
  "description": "Hurricane warning - Category 3 approaching NYC metro",
  "estimated_duration_hours": 48,
  "declared_by": "admin-001",
  "mfa_token": "987654"
}
```

**Response:**
```json
{
  "emergency_id": "emg-abc-001",
  "status": "active",
  "declared_at": "2026-05-16T14:00:00Z",
  "activated_protocols": ["EMERG-TRAF-001", "EMERG-POWER-002", "EMERG-COMMS-001"],
  "override_codes": ["ovr-xxxxxxxxxxxxxxxx"],
  "auto_notified_agencies": ["FEMA", "NYC-EM", "NYS-DHSES"],
  "estimated_impact": {
    "affected_population": 12000000,
    "affected_area_km2": 2500,
    "critical_infrastructure_at_risk": 450
  }
}
```

### Emergency Override
```http
POST /api/v1/emergency/override
```

**Request:**
```json
{
  "target": "infrastructure:node",
  "target_id": "550e8400-e29b-41d4-a716-446655440000",
  "action": "force_shutdown",
  "reason": "Prevent cascade failure - substation at risk of flooding",
  "emergency_id": "emg-abc-001",
  "override_code": "ovr-xxxxxxxxxxxxxxxx",
  "duration_minutes": 240
}
```

**Response:**
```json
{
  "override_id": "ovr-exec-001",
  "status": "executed",
  "target_id": "550e8400-e29b-41d4-a716-446655440000",
  "action": "force_shutdown",
  "executed_at": "2026-05-16T14:05:00Z",
  "auto_audited": true,
  "notifications_sent": ["operator-team-alpha", "admin-001", "agent-power-002"]
}
```

### Get Emergency Status
```http
GET /api/v1/emergency/status
```

**Response:**
```json
{
  "active_emergencies": 1,
  "current": {
    "emergency_id": "emg-abc-001",
    "type": "natural_disaster",
    "severity": 4,
    "status": "active",
    "elapsed_hours": 2.5,
    "actions_taken": 24,
    "pending_actions": 8,
    "affected_sectors": ["power", "transportation", "telecommunications"],
    "resource_allocation": {
      "compute_units": 120,
      "emergency_personnel": 450,
      "vehicles_deployed": 85
    }
  },
  "historical": []
}
```

---

## 7. Telemetry Service

`Base: /api/v1/telemetry`

### Ingest Telemetry
```http
POST /api/v1/telemetry/ingest
```

**Request:**
```json
{
  "source_id": "aq-station-nyc-001",
  "source_type": "air_quality_sensor",
  "metrics": [
    {"name": "pm25", "value": 8.2, "unit": "ug/m3", "timestamp": "2026-05-16T14:00:00Z", "quality": 0.98},
    {"name": "pm10", "value": 15.1, "unit": "ug/m3", "timestamp": "2026-05-16T14:00:00Z", "quality": 0.98},
    {"name": "temperature", "value": 22.5, "unit": "celsius", "timestamp": "2026-05-16T14:00:00Z"}
  ],
  "tags": {"sector": "environment", "region": "us-east-1", "station_type": "urban"}
}
```

**Response:**
```json
{
  "ingested": 3,
  "failed": 0,
  "ingestion_id": "ing-20260516-abc123",
  "processing_latency_ms": 12
}
```

### Get Health Dashboard
```http
GET /api/v1/telemetry/health
```

**Response:**
```json
{
  "aggregate_health": 0.92,
  "sectors": {
    "power": {"health": 0.94, "components": 450, "anomalies": 3},
    "water": {"health": 0.97, "components": 230, "anomalies": 1},
    "transportation": {"health": 0.88, "components": 1250, "anomalies": 7},
    "telecommunications": {"health": 0.96, "components": 680, "anomalies": 2},
    "environment": {"health": 0.91, "components": 340, "anomalies": 4}
  },
  "societal_health": {
    "infrastructure": 0.94,
    "environment": 0.85,
    "transportation": 0.82,
    "governance": 0.91,
    "safety": 0.88
  },
  "national_health_index": 0.89,
  "active_anomalies": 17,
  "timestamp": "2026-05-16T14:00:00Z"
}
```

### Get Metrics
```http
GET /api/v1/telemetry/metrics
```

**Query Parameters:** metric_name, source_id, time_range, aggregation (avg, max, min, p95), bucket (1m, 5m, 1h, 1d)

**Response:**
```json
{
  "metric": "pm25",
  "source_id": "aq-station-nyc-001",
  "aggregation": "avg",
  "bucket": "1h",
  "data_points": [
    {"time": "2026-05-16T12:00:00Z", "value": 7.8},
    {"time": "2026-05-16T13:00:00Z", "value": 8.1},
    {"time": "2026-05-16T14:00:00Z", "value": 8.2}
  ]
}
```

---

## 8. System Health

### Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "api-gateway",
  "version": "1.0.0",
  "uptime_seconds": 864000,
  "dependencies": {
    "database": {"status": "connected", "latency_ms": 3},
    "redis": {"status": "connected", "latency_ms": 1},
    "kafka": {"status": "connected", "latency_ms": 5},
    "opa": {"status": "available", "latency_ms": 2}
  },
  "region": "us-east-1",
  "timestamp": "2026-05-16T14:00:00Z"
}
```

### Readiness Check
```http
GET /readyz
```

**Response:** `200 OK` (all dependencies ready) or `503 Service Unavailable`

### Metrics Endpoint
```http
GET /metrics
```

**Response:** Prometheus-formatted metrics (Content-Type: text/plain)

---

## Error Responses

### Standard Error Format
```json
{
  "error": {
    "code": "INSUFFICIENT_PERMISSIONS",
    "message": "Role 'citizen' does not have permission to perform 'infrastructure:modify'",
    "details": {
      "required_role": "operator",
      "current_role": "citizen",
      "requested_action": "infrastructure:modify",
      "policy_evaluation_id": "opa-eval-abc123"
    },
    "request_id": "req-def456",
    "timestamp": "2026-05-16T14:00:00Z"
  }
}
```

### Error Codes
| Code | HTTP Status | Description |
|------|-------------|-------------|
| INSUFFICIENT_PERMISSIONS | 403 | Role lacks required permission |
| UNAUTHENTICATED | 401 | Missing or invalid JWT |
| RATE_LIMIT_EXCEEDED | 429 | Too many requests |
| VALIDATION_ERROR | 422 | Invalid request body/params |
| RESOURCE_NOT_FOUND | 404 | Requested resource not found |
| CONFLICT | 409 | Resource state conflict |
| EMERGENCY_OVERRIDE_REQUIRED | 403 | Action requires emergency session |
| POLICY_VIOLATION | 403 | Action blocked by OPA policy |
| INTERNAL_ERROR | 500 | Unexpected system error |
| SERVICE_UNAVAILABLE | 503 | Downstream dependency failure |
| EMERGENCY_ACTIVE | 409 | Action blocked due to active emergency |
| SECTOR_ISOLATED | 403 | Sector is currently isolated |
