# CIVIC-AI SINGULARITY — Platform Administration Guide

> **Version:** 1.0.0  
> **Classification:** INTERNAL  
> **Target Audience:** Platform Administrators

---

## Architecture Overview

CIVIC-AI Singularity is a national-scale civic infrastructure management platform that uses AI agents to monitor, optimize, and control public infrastructure across multiple sectors (power, water, transportation, environment, telecommunications, emergency services).

### Platform Architecture

```
┌──────────────────────────────────────────────────────────────────────┐
│                        PLATFORM ADMINISTRATION                        │
│                                                                      │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────────┐    │
│  │ Service  │  │ Monitor  │  │ Security │  │ Backup &         │    │
│  │ Mgmt    │  │ & Alerts │  │ Mgmt    │  │ Recovery         │    │
│  └──────────┘  └──────────┘  └──────────┘  └──────────────────┘    │
│       │              │             │                  │              │
│  ┌────▼──────┐  ┌────▼──────┐  ┌───▼───────┐  ┌─────▼──────────┐   │
│  │K8s/ArgoCD │  │Grafana    │  │IAM/OPA    │  │TimescaleDB     │   │
│  │Deployment │  │Prometheus │  │Vault/Cert │  │S3/WAL Archiver │   │
│  └───────────┘  └───────────┘  └───────────┘  └────────────────┘   │
└──────────────────────────────────────────────────────────────────────┘
```

### Component Overview

| Component | Purpose | Admin Interface |
|-----------|---------|-----------------|
| API Gateway | Request routing, auth, rate limiting | `kubectl -n civic-platform` |
| Auth Service | JWT issuance, MFA, session mgmt | API + Vault |
| OPA Engine | Policy evaluation (Rego) | `http://opa:8181/v1/` |
| TimescaleDB | Primary data store | `psql` direct |
| Redis Cache | Session store, rate limiting | `redis-cli` |
| Kafka | Event streaming | `kafka-topics` CLI |
| AI Agents | Autonomous operations | API `/v1/agents` |
| Prometheus | Metrics collection | `http://prometheus:9090` |
| Grafana | Visualization and alerts | `http://grafana:3000` |

---

## Service Management

### Starting and Stopping Services

**Kubernetes-based management:**
```bash
# Scale a service up
kubectl scale deployment/infrastructure-svc -n civic-platform --replicas=5

# Scale a service down
kubectl scale deployment/infrastructure-svc -n civic-platform --replicas=2

# Restart a service (rolling restart)
kubectl rollout restart deployment/infrastructure-svc -n civic-platform

# Check deployment status
kubectl rollout status deployment/infrastructure-svc -n civic-platform

# View service logs
kubectl logs -n civic-platform -l app.kubernetes.io/component=infrastructure-svc --tail=100 -f

# View all services status
kubectl get deployments -n civic-platform
```

**ArgoCD-based management:**
```bash
# Sync application
argocd app sync infrastructure-svc

# View application status
argocd app get infrastructure-svc

# Rollback to previous version
argocd app rollback infrastructure-svc --prune

# List all applications
argocd app list
```

### Maintenance Mode
```bash
# Put a service into maintenance
kubectl patch deployment infrastructure-svc -n civic-platform -p \
  '{"spec": {"replicas": 0}}'

# Drain a node for maintenance
kubectl drain node-001 --ignore-daemonsets --delete-emptydir-data
kubectl uncordon node-001

# Schedule maintenance window via admin API
curl -X POST https://api.civic-ai.singularity/v1/admin/maintenance \
  -H "Authorization: Bearer $ADMIN_JWT" \
  -d '{
    "service": "infrastructure-svc",
    "start_time": "2026-05-17T02:00:00Z",
    "end_time": "2026-05-17T04:00:00Z",
    "reason": "Database migration v2.1"
  }'
```

---

## Monitoring and Alerts

### Dashboards

Access Grafana at `https://grafana.civic-ai.singularity` (admin credentials in Vault).

**Pre-built Dashboards:**

| Dashboard | Description | Refresh |
|-----------|-------------|---------|
| Platform Overview | Global health, sector status, key metrics | 30s |
| Infrastructure Health | Per-node health, capacity, utilization | 15s |
| Traffic Management | Real-time traffic, signal optimization | 10s |
| Environmental Monitor | Air quality, weather, alerts | 5min |
| Agent Performance | Decision volume, accuracy, latency | 30s |
| Telemetry Pipeline | Ingestion rate, queue depth, lag | 15s |
| Security Dashboard | Auth attempts, policy violations, anomalies | 1min |
| SLO/SLI Tracking | Service level attainment, error budgets | 5min |
| Capacity Planning | Resource usage trends, growth forecasts | 1hour |

### Alert Configuration

**Managing Alert Rules:**
```bash
# Alert rules are defined in PrometheusRule CRDs
kubectl edit prometheusrule civic-platform-alerts -n monitoring

# Example rule definition (already applied):
# - alert: InfrastructureHealthCritical
#   expr: civic_infrastructure_health < 0.5
#   for: 5m
#   labels:
#     severity: critical
#     channel: '#civic-sre-critical'
#   annotations:
#     summary: "Sector {{ $labels.sector }} health critical"
```

**Alert Channels:**
- Critical: PagerDuty (phone call) + Slack `#civic-sre-critical`
- Warning: Slack `#civic-sre-warning` + email
- Info: Slack `#civic-sre-info`

**Silencing Alerts:**
```bash
# Via AlertManager API
curl -X POST http://alertmanager.monitoring:9093/api/v2/silences \
  -d '{
    "matchers": [{"name": "alertname", "value": "InfrastructureHealthCritical", "isRegex": false}],
    "startsAt": "2026-05-17T02:00:00Z",
    "endsAt": "2026-05-17T04:00:00Z",
    "createdBy": "admin-001",
    "comment": "Scheduled maintenance window"
  }'

# Via Grafana
# Silence from Grafana UI → Alerting → Silences
```

---

## User Management (RBAC)

### Role Management

**Available Roles (from IAM policy):**
- `citizen` — Self-service access (level 1)
- `analyst` — Data query and reporting (level 2)
- `operator` — Daily operations (level 3)
- `system_agent` — AI agent automation (level 4)
- `emergency_responder` — Crisis management (level 5)
- `auditor` — Read-only compliance (level 6)
- `administrator` — Full system control (level 7)

**Managing Users:**
```bash
# List all users
curl -s https://api.civic-ai.singularity/v1/admin/users \
  -H "Authorization: Bearer $ADMIN_JWT" | jq '.'

# Create a new user
curl -X POST https://api.civic-ai.singularity/v1/admin/users \
  -H "Authorization: Bearer $ADMIN_JWT" \
  -d '{
    "username": "jdoe",
    "email": "jdoe@city.gov",
    "role": "operator",
    "sector": "transportation",
    "region": "us-east-1",
    "mfa_enabled": true
  }'

# Update user role
curl -X PATCH https://api.civic-ai.singularity/v1/admin/users/jdoe \
  -H "Authorization: Bearer $ADMIN_JWT" \
  -d '{"role": "analyst"}'

# Deactivate user
curl -X POST https://api.civic-ai.singularity/v1/admin/users/jdoe/deactivate \
  -H "Authorization: Bearer $ADMIN_JWT"

# Delete user (requires 2-admin approval)
curl -X DELETE https://api.civic-ai.singularity/v1/admin/users/jdoe \
  -H "Authorization: Bearer $ADMIN_JWT" \
  -H "X-Approval-Token: $APPROVAL_TOKEN"
```

**Audit User Actions:**
```bash
# View user activity
curl -s "https://api.civic-ai.singularity/v1/governance/audit?actor=jdoe&limit=50" \
  -H "Authorization: Bearer $ADMIN_JWT" | jq '.'
```

### Managing API Keys
```bash
# Generate API key for service account
curl -X POST https://api.civic-ai.singularity/v1/admin/api-keys \
  -H "Authorization: Bearer $ADMIN_JWT" \
  -d '{
    "name": "telemetry-ingester-key",
    "owner_id": "svc-telemetry-001",
    "owner_type": "service_account",
    "roles": ["system_agent"],
    "permissions": {"actions": ["telemetry:ingest"]},
    "rate_limit": 10000,
    "expires_at": "2027-05-16T00:00:00Z"
  }'

# Revoke API key
curl -X DELETE https://api.civic-ai.singularity/v1/admin/api-keys/key_abc123 \
  -H "Authorization: Bearer $ADMIN_JWT"
```

### Session Management
```bash
# List active sessions
curl -s https://api.civic-ai.singularity/v1/admin/sessions \
  -H "Authorization: Bearer $ADMIN_JWT" | jq '.'

# Terminate a session
curl -X DELETE https://api.civic-ai.singularity/v1/admin/sessions/sess_abc123 \
  -H "Authorization: Bearer $ADMIN_JWT"

# Terminate all sessions for a user
curl -X DELETE https://api.civic-ai.singularity/v1/admin/users/jdoe/sessions \
  -H "Authorization: Bearer $ADMIN_JWT"
```

---

## Backup and Recovery

### Database Backups

**Automated Backups (configured in cron):**
```bash
# Daily full backup at 02:00 UTC
0 2 * * * /usr/local/bin/civic-backup.sh

# Continuous WAL archiving (streaming replication)
# Data is automatically archived to S3 via pg_receivewal
```

**Manual Backup:**
```bash
# Trigger immediate backup
curl -X POST https://api.civic-ai.singularity/v1/admin/backup \
  -H "Authorization: Bearer $ADMIN_JWT" \
  -d '{"type": "full", "description": "Pre-migration backup"}'

# Backup status
curl -s https://api.civic-ai.singularity/v1/admin/backup/latest \
  -H "Authorization: Bearer $ADMIN_JWT" | jq '.'

# List available backups
aws s3 ls s3://civic-backups/database/
```

### Recovery Procedures

**Point-in-Time Recovery (PITR):**
```bash
# Step 1: Stop application traffic to database
kubectl scale deployment/api-gateway -n civic-platform --replicas=0

# Step 2: Restore database to specific timestamp
pg_restore -d civic_singularity \
  --format=custom \
  --target-time="2026-05-15 14:00:00+00" \
  /backups/civic_full_20260515.dump

# Step 3: Apply WAL up to target time
pg_wal_replay --target-time="2026-05-15 14:00:00+00"

# Step 4: Verify data integrity
psql -d civic_singularity -c "
SELECT count(*) FROM civic_governance.audit_trail;
SELECT count(*) FROM civic_infrastructure.nodes;
"

# Step 5: Restore application traffic
kubectl scale deployment/api-gateway -n civic-platform --replicas=3
```

**Cross-Region Restore:**
```bash
# From standby region (us-west-2)
# Promote standby to primary
kubectl exec statefulset/timescaledb-replica -n civic-platform -- \
  pg_ctl promote

# Update DNS to point to new primary
aws route53 change-resource-record-sets \
  --hosted-zone-id ZONEID \
  --change-batch '{
    "Changes": [{
      "Action": "UPSERT",
      "ResourceRecordSet": {
        "Name": "db.civic-ai.singularity",
        "Type": "CNAME",
        "TTL": 30,
        "ResourceRecords": [{"Value": "timescaledb-us-west-2.civic-platform"}]
      }
    }]
  }'
```

---

## Security Maintenance

### Certificate Management
```bash
# Check certificate expiry
kubectl get certificate -n civic-platform

# Force certificate renewal
kubectl certificate approve <csr-name>

# Revoke compromised certificate
kubectl delete certificate api-gateway-tls -n civic-platform
# cert-manager will auto-issue new certificate
```

### Key Rotation
```bash
# Rotate database credentials
vault write database/rotate-root/civic-db

# Rotate encryption keys
vault write -f transit/keys/civic-master/rotate

# Rotate JWT signing key
kubectl exec deploy/auth-service -n civic-platform -- \
  python rotate_jwt_key.py
```

### Security Patches
```bash
# Update base images
docker build --no-cache -t civic-service:latest -f infra/docker/Dockerfile.service .
docker push <registry>/civic-service:latest
kubectl set image deployment/infrastructure-svc civic-service=<registry>/civic-service:latest

# Update Kubernetes version
eksctl upgrade cluster --name civic-prod --version 1.29

# Update Istio
istioctl upgrade -f infra/kubernetes/istio-config.yaml
```

---

## Performance Optimization

### Database Optimization
```sql
-- Analyze query performance
EXPLAIN ANALYZE SELECT * FROM civic_telemetry.metrics
WHERE time > now() - interval '1 hour'
AND metric_name = 'pm25';

-- Check for missing indexes
SELECT schemaname, tablename, seq_scan, seq_tup_read, idx_scan
FROM pg_stat_user_tables
ORDER BY seq_scan DESC;

-- Vacuum and analyze
VACUUM ANALYZE civic_telemetry.metrics;
VACUUM ANALYZE civic_governance.audit_trail;

-- Reindex
REINDEX INDEX idx_telemetry_time;
```

### Service Optimization
```bash
# Check service resource usage
kubectl top pods -n civic-platform

# Adjust resource limits
kubectl set resources deployment/infrastructure-svc -n civic-platform \
  --limits=cpu=2,memory=4Gi \
  --requests=cpu=500m,memory=1Gi

# Enable caching for frequently accessed data
# Redis cache TTL is configured in environment variables
```

### Kafka Optimization
```bash
# Increase partition count for telemetry topic
kafka-topics --bootstrap-server kafka:9092 --alter \
  --topic telemetry --partitions 48

# Increase consumer parallelism
kubectl scale deployment/telemetry-consumer -n civic-platform --replicas=12
```

---

## Troubleshooting Guide

### Common Issues

| Issue | Symptom | Resolution |
|-------|---------|------------|
| Service crash loop | Pod restarting continuously | Check logs: `kubectl logs pod-name --previous` |
| Database connection timeout | API returns 503 | Check connection pool: `kubectl exec deploy/pgbouncer -- pgbouncer -c "SHOW POOLS;"` |
| High memory usage | OOMKilled pods | Increase memory limits or fix memory leak |
| Slow query performance | API latency > 5s | Run `EXPLAIN ANALYZE`, add missing indexes |
| Certificate expiry | TLS handshake errors | Check `kubectl get certificate`, force renewal |
| Agent stuck | Decisions not being made | Check agent logs for error, restart pod |
| Kafka consumer lag | Delayed telemetry | Add consumers, check for processing errors |
| OPA evaluation timeout | 403 errors | Optimize Rego rules, increase OPA resources |

### Debugging Procedures

**Debug a slow endpoint:**
```bash
# Enable debug logging
kubectl exec deploy/api-gateway -n civic-platform -- \
  curl -X POST localhost:8000/admin/debug \
  -d '{"service": "infrastructure-svc", "level": "debug"}'

# Trace a specific request
# Add header: X-Debug-Trace: true
# Response includes tracing headers for Tempo lookup

# Check span in Tempo
# tempo.civic-ai.singularity/trace/<trace_id>
```

**Debug an agent decision failure:**
```bash
# Check OPA evaluation
curl -s http://opa.civic-platform:8181/v1/data/civic/platform/agent_action_allowed \
  -H "Content-Type: application/json" \
  -d '{
    "input": {
      "agent": {
        "role": "system_agent",
        "id": "agent-traffic-001",
        "active": true,
        "capabilities": {"signal_optimization": true}
      },
      "action": "signal_optimization",
      "confidence": 0.85
    }
  }' | jq '.'

# Trace decision in agent logs
kubectl logs -n civic-platform -l agent-id=agent-traffic-001 --tail=200
```

**Debug telemetry ingestion:**
```bash
# Check Kafka topic
kafka-console-consumer --bootstrap-server kafka:9092 \
  --topic telemetry --from-beginning --max-messages=5

# Check telemetry processor health
curl -s http://telemetry-processor.civic-platform:8000/health | jq '.'

# Check for failed ingestions
curl -s https://api.civic-ai.singularity/v1/telemetry/status | jq '.failed_batches'
```

---

## Appendix: Admin API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/v1/admin/users` | GET/POST | List/create users |
| `/v1/admin/users/{id}` | PATCH/DELETE | Update/delete user |
| `/v1/admin/users/{id}/sessions` | DELETE | Terminate all user sessions |
| `/v1/admin/api-keys` | GET/POST | List/create API keys |
| `/v1/admin/api-keys/{id}` | DELETE | Revoke API key |
| `/v1/admin/maintenance` | POST | Schedule maintenance |
| `/v1/admin/backup` | POST | Trigger manual backup |
| `/v1/admin/backup/latest` | GET | Latest backup status |
| `/v1/admin/audit` | GET | Full audit trail access |
| `/v1/admin/config` | GET/PUT | Platform configuration |
| `/v1/admin/secrets/rotate` | POST | Rotate secrets |
| `/v1/admin/certificates` | GET | Certificate status |
| `/v1/admin/vault/status` | GET | Vault seal status |
