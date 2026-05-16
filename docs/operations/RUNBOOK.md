# CIVIC-AI SINGULARITY — Operations Runbook

> **Version:** 1.0.0  
> **Classification:** INTERNAL  
> **Primary On-Call:** #civic-sre-pagerduty  
> **Escalation:** #civic-engineering-oncall

---

## System Health Checks

### Daily Health Checks

```bash
# 1. Check all services are healthy
kubectl get pods -n civic-platform --all-namespaces | grep -v Running | grep -v Completed

# 2. Check API gateway health
curl -s https://api.civic-ai.singularity/health | jq .

# 3. Check database connectivity
psql -h timescaledb-primary.civic-platform -U civic -d civic_singularity \
  -c "SELECT count(*) FROM civic_telemetry.metrics WHERE time > now() - interval '5 minutes';"

# 4. Check Kafka consumer lag
kafka-consumer-groups --bootstrap-server kafka:9092 --group telemetry-processor --describe

# 5. Check OPA policy status
curl -s http://opa.civic-platform:8181/v1/policies | jq '.result | length'

# 6. Check agent plane health
curl -s https://api.civic-ai.singularity/v1/agents?status=error | jq '.data | length'

# 7. Check Prometheus targets
curl -s http://prometheus.monitoring:9090/api/v1/targets | jq '.data.activeTargets | length'
```

### Weekly Health Assessment
- Review all SLO attainment for the past 7 days
- Analyze anomaly trends and patterns
- Verify backup integrity (test restore from random backup)
- Review agent decision accuracy metrics
- Check certificate expiry dates (renew if < 30 days)
- Audit recent policy changes
- Review capacity planning metrics

---

## Common Incident Responses

### Incident 1: Service Degraded (Health < 0.7)

**Symptoms:**
- Alert: `InfrastructureHealthCritical` or `InfrastructureHealthWarning`
- Dashboard shows health drop in specific sector
- Users report slow response times

**Response:**
```bash
# Step 1: Acknowledge the alert
# In PagerDuty or OpsGenie

# Step 2: Identify the affected sector
curl -s https://api.civic-ai.singularity/v1/telemetry/health | jq '.sectors'

# Step 3: Check specific node health
curl -s https://api.civic-ai.singularity/v1/infrastructure/health?sector=power | jq .

# Step 4: View recent anomalies
curl -s https://api.civic-ai.singularity/v1/telemetry/anomalies?limit=20 | jq '.'

# Step 5: Check logs
kubectl logs -n civic-platform -l app.kubernetes.io/component=infrastructure-svc --tail=100

# Step 6: Check resource utilization
kubectl top pods -n civic-platform

# Step 7: Restart degraded pods if necessary
kubectl rollout restart deployment/infrastructure-svc -n civic-platform

# Step 8: Monitor recovery
watch -n 30 'curl -s https://api.civic-ai.singularity/v1/telemetry/health | jq .'
```

**Resolution Criteria:**
- Health returns to > 0.9 for 15 consecutive minutes
- All alerts clear
- No new anomalies detected

---

### Incident 2: Agent Decision Failure Spike

**Symptoms:**
- Alert: `AgentDecisionFailure`
- High error rate in agent decision logs
- Agents stuck in "error" state

**Response:**
```bash
# Step 1: Check agent status
curl -s https://api.civic-ai.singularity/v1/agents?status=error | jq '.data[:10]'

# Step 2: Check agent logs
kubectl logs -n civic-platform -l civic-zone=agent-plane --tail=50 | grep ERROR

# Step 3: Check agent policy evaluation
curl -s http://opa.civic-platform:8181/v1/data/civic/platform/agent_action_allowed \
  -H "Content-Type: application/json" -d '{"input": {"agent": {"role": "system_agent", "active": true}, "action": "..."}}'

# Step 4: Restart problematic agents
kubectl delete pod -n civic-platform -l agent-id=agent-traffic-001

# Step 5: If systemic, restart agent plane
kubectl rollout restart statefulset/agent-runtime -n civic-platform

# Step 6: Verify agent recovery
watch -n 30 'curl -s https://api.civic-ai.singularity/v1/agents?status=error | jq ".total"'
```

---

### Incident 3: Database Performance Degradation

**Symptoms:**
- High query latency
- Connection pool exhaustion
- Slow telemetry ingestion

**Response:**
```bash
# Step 1: Check database connections
psql -h timescaledb-primary -U civic -d civic_singularity -c "SELECT count(*) FROM pg_stat_activity;"

# Step 2: Identify slow queries
psql -h timescaledb-primary -U civic -d civic_singularity -c "
SELECT query, total_time, calls, mean_time
FROM pg_stat_statements
ORDER BY mean_time DESC
LIMIT 10;"

# Step 3: Check for locks
psql -h timescaledb-primary -U civic -d civic_singularity -c "
SELECT blocked_locks.pid AS blocked_pid,
       blocking_locks.pid AS blocking_pid
FROM pg_catalog.pg_locks blocked_locks
JOIN pg_catalog.pg_locks blocking_locks ON blocked_locks.locktype = blocking_locks.locktype;"

# Step 4: Check disk space
psql -h timescaledb-primary -U civic -d civic_singularity -c "
SELECT pg_size_pretty(pg_database_size('civic_singularity'));"

# Step 5: Terminate problematic queries if necessary
SELECT pg_terminate_backend(<pid>);

# Step 6: Increase connection pool if needed
kubectl edit configmap/pgbouncer-config -n civic-platform

# Step 7: Consider read replica for analytics queries
# Route analytics queries to: timescaledb-replica.civic-platform
```

---

### Incident 4: Kafka Consumer Lag

**Symptoms:**
- Alert: `KafkaConsumerGroupLag`
- Telemetry ingestion delay
- Processing backlog growing

**Response:**
```bash
# Step 1: Check consumer group status
kafka-consumer-groups --bootstrap-server kafka:9092 \
  --group telemetry-processor --describe

# Step 2: Check if consumers are alive
kubectl get pods -n civic-platform -l app.kubernetes.io/component=telemetry-processor

# Step 3: Increase consumer parallelism
kubectl scale deployment/telemetry-processor -n civic-platform --replicas=10

# Step 4: Check for processing errors in consumer logs
kubectl logs -n civic-platform -l app.kubernetes.io/component=telemetry-processor --tail=200 | grep ERROR

# Step 5: If specific partition is stuck, reset offset
kafka-consumer-groups --bootstrap-server kafka:9092 \
  --group telemetry-processor --reset-offsets --to-latest \
  --topic telemetry --partition 5 --execute

# Step 6: Monitor lag reduction
watch -n 10 'kafka-consumer-groups --bootstrap-server kafka:9092 \
  --group telemetry-processor --describe | awk "{print \$6}"'
```

---

## Emergency Procedures

### Emergency Activation
```bash
# Step 1: Authenticate with MFA
# Emergency session requires elevated privileges

# Step 2: Declare emergency
curl -X POST https://api.civic-ai.singularity/v1/emergency/declare \
  -H "Authorization: Bearer $JWT" \
  -H "X-Emergency-Session: true" \
  -d '{
    "emergency_type": "infrastructure_failure",
    "severity_level": 4,
    "affected_sectors": ["power", "transportation"],
    "affected_region": "us-east-1",
    "description": "Major power grid failure - cascading outages detected",
    "estimated_duration_hours": 6
  }'

# Step 3: Activate override protocols
curl -X POST https://api.civic-ai.singularity/v1/emergency/override \
  -H "Authorization: Bearer $JWT" \
  -H "X-Emergency-Session: true" \
  -H "X-Override-Code: $OVERRIDE_CODE" \
  -d '{
    "target": "infrastructure:node",
    "target_id": "node-001",
    "action": "emergency_throttle",
    "reason": "Prevent cascade failure"
  }'

# Step 4: Notify all stakeholders
# Emergency broadcast system sends notifications

# Step 5: Isolate affected sectors if needed
# Network policies auto-update based on emergency scope

# Step 6: Monitor resolution
kubectl get pods -n civic-platform -w
```

### System Isolation
```bash
# Isolate a specific sector
kubectl label nodes -l topology.kubernetes.io/zone=affected-zone civic-emergency-active=true

# Network policies will automatically restrict traffic to/from isolated nodes

# Verify isolation
kubectl exec -n civic-platform deploy/api-gateway -- curl -s http://isolated-service:8000/health
# Should timeout or return 503
```

### Emergency Rollback
```bash
# Rollback to previous deployment
kubectl rollout undo deployment/infrastructure-svc -n civic-platform

# Rollback database migration
psql -h timescaledb-primary -U civic -d civic_singularity -f /rollbacks/migration_rollback_20260515.sql

# Restore configuration
kubectl apply -f infra/kubernetes/configmaps/previous-config-backup.yaml
```

---

## Capacity Planning

### Monitoring Capacity Trends
```bash
# Check cluster resource usage
kubectl top nodes
kubectl top pods -n civic-platform

# Check Prometheus for trends
# Query: sum(container_cpu_usage_seconds_total) by (namespace)
# Query: sum(container_memory_usage_bytes) by (namespace)

# Check database size growth
psql -d civic_singularity -c "
SELECT time_bucket('7 days', time) AS week,
       count(*) AS rows,
       pg_size_pretty(sum(pg_column_size(metric_value)))
FROM civic_telemetry.metrics
GROUP BY week
ORDER BY week DESC
LIMIT 12;"
```

### Scaling Triggers
| Metric | Threshold | Action |
|--------|-----------|--------|
| CPU utilization | > 70% for 10 min | Scale out service |
| Memory utilization | > 80% for 10 min | Scale out service |
| P99 latency | > 2s for 5 min | Scale out service |
| Database connections | > 80% of pool | Increase pool size |
| Kafka consumer lag | > 10000 messages | Add consumers |
| Disk usage | > 75% | Add storage / clean up |

---

## Performance Tuning

### PostgreSQL Tuning
```ini
# postgresql.conf tunings for civic workload
shared_buffers = '8GB'              # 25% of RAM
effective_cache_size = '24GB'       # 75% of RAM
work_mem = '64MB'                   # per operation
maintenance_work_mem = '1GB'
random_page_cost = 1.1              # SSD storage
effective_io_concurrency = 200      # SSD
wal_buffers = '64MB'
max_connections = 200               # PgBouncer handles pooling
```

### Kafka Tuning
```properties
# Increased throughput for telemetry
num.network.threads=8
num.io.threads=16
socket.send.buffer.bytes=1024000
socket.receive.buffer.bytes=1024000
socket.request.max.bytes=104857600
log.segment.bytes=1073741824
log.retention.hours=2160
log.retention.bytes=-1
```

### Agent Plane Tuning
- Increase `max_sessions` in agent config for higher concurrency
- Adjust `batch_size` and `max_pending_tasks` per agent role
- Monitor agent memory store TTL and compaction frequency

---

## Security Incident Response

### Suspected Breach
```bash
# Step 1: Isolate affected systems
kubectl label node <affected-node> civic-emergency-active=true
# Network policy restricts traffic immediately

# Step 2: Rotate all credentials
# Revoke current JWT tokens
kubectl exec -n civic-platform deploy/auth-service -- \
  python -c "from auth import revoke_all_tokens; revoke_all_tokens()"

# Step 3: Enable enhanced audit logging
# All actions are now logged with full detail

# Step 4: Capture forensic data
kubectl logs -n civic-platform -l app.kubernetes.io/part-of=civic-ai-singularity \
  --since=24h > /tmp/forensic_logs_$(date +%Y%m%d).txt

# Step 5: Engage security team
# Notify #civic-security channel
# Initiate incident investigation

# Step 6: Audit trail review
psql -d civic_singularity -c "
SELECT * FROM civic_governance.audit_trail
WHERE timestamp > now() - interval '24 hours'
AND action IN ('user:login', 'policy:modify', 'security:configure')
ORDER BY timestamp DESC
LIMIT 100;"
```

### Compromised Key Rotation
```bash
# Step 1: Identify compromised key
curl -s https://vault.civic-platform:8200/v1/transit/keys/civic-master

# Step 2: Disable key
vault write -f transit/keys/civic-master/disable

# Step 3: Rotate key
vault write -f transit/keys/civic-master/rotate

# Step 4: Re-encrypt data with new key
vault write transit/rewrap/civic-master ciphertext=<old-ciphertext>

# Step 5: Verify new key is active
vault read transit/keys/civic-master | grep latest_version

# Step 6: Audit the event
psql -d civic_singularity -c "
INSERT INTO civic_governance.audit_trail
(action, actor, actor_type, target, target_type, changes)
VALUES ('encryption:key_rotate', 'sre-001', 'admin', 'civic-master', 'encryption_key',
        '{\"action\": \"emergency_rotation\", \"reason\": \"potential_compromise\"}');"
```

---

## Rollback Procedures

### Application Rollback
```bash
# Rollback via ArgoCD
argocd app rollback infrastructure-svc --prune

# Rollback via kubectl
kubectl rollout undo deployment/infrastructure-svc -n civic-platform --to-revision=3

# Verify rollback
kubectl rollout status deployment/infrastructure-svc -n civic-platform
```

### Database Schema Rollback
```sql
-- Execute rollback migration
BEGIN;
DROP TABLE IF EXISTS civic_infrastructure.new_table;
-- Undo any data migrations
UPDATE civic_agents.agents SET capabilities = capabilities - 'new_capability';
COMMIT;

-- Verify schema integrity
SELECT count(*) FROM information_schema.tables WHERE table_schema LIKE 'civic_%';
```

### Full Platform Rollback
```bash
# Step 1: Restore database from backup (see DEPLOYMENT.md)
# Step 2: Rollback Kubernetes deployments to known-good versions
kubectl rollout undo deployment/api-gateway -n civic-platform
kubectl rollout undo deployment/auth-service -n civic-platform
kubectl rollout undo statefulset/timescaledb -n civic-platform

# Step 3: Restore OPA policies
kubectl create configmap opa-policies --from-file=infra/security/opa/ --dry-run=client -o yaml | kubectl replace -f -

# Step 4: Verify all services healthy
curl -s https://api.civic-ai.singularity/health | jq .
```

---

## On-Call Rotation

### Primary Responsibilities
- Monitor alerts and dashboards (24x7 coverage)
- Respond to incidents within 5 minutes (critical), 15 minutes (high)
- Triage and resolve or escalate incidents
- Document incident timelines and resolution steps
- Participate in weekly incident review

### Handoff Procedure
1. Review all open incidents and their status
2. Walk through active alert configurations
3. Share any ongoing maintenance activities
4. Verify monitoring tools are accessible
5. Update on-call schedule if needed

---

## Appendix: Useful Commands

### Kubernetes
```bash
# Get all civic pods
kubectl get pods -n civic-platform -l app.kubernetes.io/part-of=civic-ai-singularity

# Stream all civic logs
stern -n civic-platform -l app.kubernetes.io/part-of=civic-ai-singularity

# Port forward to database
kubectl port-forward service/timescaledb 5432:5432 -n civic-platform

# Exec into a pod
kubectl exec -it deploy/infrastructure-svc -n civic-platform -- /bin/bash

# View recent events
kubectl get events -n civic-platform --sort-by='.lastTimestamp'
```

### Database
```bash
# Connection string
psql "postgresql://civic:password@timescaledb-primary.civic-platform:5432/civic_singularity?sslmode=require"

# Check table sizes
psql -d civic_singularity -c "SELECT relname, pg_size_pretty(pg_total_relation_size(relid)) FROM pg_catalog.pg_statio_user_tables ORDER BY pg_total_relation_size(relid) DESC LIMIT 10;"

# Check replication lag
psql -d civic_singularity -c "SELECT now() - pg_last_xact_replay_timestamp() AS replication_lag;"
```

### Telemetry
```bash
# Quick health check
curl -s https://api.civic-ai.singularity/v1/telemetry/health | jq .

# Check ingestion rate
curl -s "https://api.civic-ai.singularity/v1/telemetry/metrics?metric_name=ingestion_rate&time_range=1h&aggregation=avg" | jq .
```
