# CIVIC-AI SINGULARITY — Deployment Guide

> **Version:** 1.0.0  
> **Classification:** INTERNAL

---

## Prerequisites

### Required Tools
| Tool | Version | Purpose |
|------|---------|---------|
| Python | 3.12+ | Service runtime |
| Node.js | 20 LTS | Web frontend |
| Docker | 24+ | Containerization |
| Kubernetes | 1.28+ | Container orchestration |
| kubectl | 1.28+ | K8s CLI |
| Helm | 3.14+ | K8s package manager |
| Terraform | 1.7+ | Infrastructure as code |
| ArgoCD CLI | 2.10+ | GitOps deployment |
| Istio CLI | 1.21+ | Service mesh |
| psql | 16 | Database client |

### Cloud Resources
- AWS account with permissions for: EKS, RDS, ElastiCache, MSK, S3, Route53
- Domain with DNS managed in Route53
- SSL certificate via AWS Certificate Manager or cert-manager
- VPC with public/private subnets across 3 availability zones

### Access Credentials
- Docker registry credentials (ECR or Docker Hub)
- GitHub PAT with repo and package read access
- Vault unseal keys (3 of 5 key shares)
- Database master passwords

---

## Local Development Setup

### 1. Clone Repository
```bash
git clone https://github.com/civic-ai/singularity.git
cd singularity
```

### 2. Python Environment
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# or
.venv\Scripts\Activate.ps1  # Windows

pip install -r packages/observability/requirements.txt
pip install -r packages/api-gateway/requirements.txt
```

### 3. Install Dependencies
```bash
# Install pnpm (if not installed)
npm install -g pnpm

# Install workspace dependencies
pnpm install
```

### 4. Local Infrastructure
```bash
# Start local dependencies with Docker Compose
docker-compose -f infra/docker/docker-compose.yml up -d

# This starts:
# - PostgreSQL + TimescaleDB (port 5432)
# - Redis (port 6379)
# - Kafka (port 9092)
# - Prometheus (port 9090)
# - Grafana (port 3000)
# - OPA (port 8181)
```

### 5. Environment Variables
```bash
# Copy example env
cp .env.example .env

# Required variables:
export DATABASE_URL="postgresql://civic:civic@localhost:5432/civic_singularity"
export REDIS_URL="redis://localhost:6379/0"
export KAFKA_BOOTSTRAP_SERVERS="localhost:9092"
export OPA_URL="http://localhost:8181"
export JWT_SECRET="your-local-secret"
export CIVIC_ENVIRONMENT="development"
export CIVIC_REGION="us-east-1"
```

### 6. Database Setup
```bash
# Create database
createdb civic_singularity

# Run schema migrations
psql -d civic_singularity -f docs/architecture/database-schemas.sql

# Create TimescaleDB hypertables
psql -d civic_singularity -c "SELECT create_hypertable('civic_telemetry.metrics', 'time');"
psql -d civic_singularity -c "SELECT create_hypertable('civic_infrastructure.health_snapshots', 'time');"
```

### 7. Run Services
```bash
# Start API gateway
cd packages/api-gateway && uvicorn src.main:app --reload --port 8000

# Start a service (e.g., infrastructure)
cd packages/services/infrastructure && uvicorn src.main:app --reload --port 8001

# Start web frontend
cd packages/web && pnpm dev
```

---

## Docker Deployment

### Build Images
```bash
# Build all images
docker build -t civic-api-gateway:latest -f infra/docker/Dockerfile.api-gateway .
docker build -t civic-service:latest -f infra/docker/Dockerfile.service .
docker build -t civic-web:latest -f infra/docker/Dockerfile.web .

# Tag and push to registry
docker tag civic-api-gateway:latest <registry>/civic-api-gateway:latest
docker push <registry>/civic-api-gateway:latest
```

### Docker Compose (Full Stack)
```yaml
# infra/docker/docker-compose.yml
version: "3.9"
services:
  postgres:
    image: timescale/timescaledb:2-pg16
    environment:
      POSTGRES_DB: civic_singularity
      POSTGRES_USER: civic
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ../docs/architecture/database-schemas.sql:/docker-entrypoint-initdb.d/schema.sql
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    command: redis-server --requirepass ${REDIS_PASSWORD}
    ports:
      - "6379:6379"

  kafka:
    image: confluentinc/cp-kafka:7.6
    environment:
      KAFKA_BROKER_ID: 1
      KAFKA_ZOOKEEPER_CONNECT: zookeeper:2181
      KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://localhost:9092
    ports:
      - "9092:9092"

  api-gateway:
    image: <registry>/civic-api-gateway:latest
    environment:
      DATABASE_URL: postgresql://civic:${DB_PASSWORD}@postgres:5432/civic_singularity
      REDIS_URL: redis://:${REDIS_PASSWORD}@redis:6379/0
      OPA_URL: http://opa:8181
    ports:
      - "8000:8000"
    depends_on: [postgres, redis, opa]

  opa:
    image: openpolicyagent/opa:latest
    command: run --server --watch /policies
    volumes:
      - ../security/opa:/policies
    ports:
      - "8181:8181"

  prometheus:
    image: prom/prometheus:latest
    volumes:
      - ../monitoring/prometheus:/etc/prometheus
    ports:
      - "9090:9090"

  grafana:
    image: grafana/grafana:latest
    environment:
      GF_SECURITY_ADMIN_PASSWORD: ${GRAFANA_PASSWORD}
    volumes:
      - grafana_data:/var/lib/grafana
    ports:
      - "3000:3000"
```

---

## Kubernetes Deployment

### 1. Create Cluster
```bash
# Using Terraform
cd infra/terraform
terraform init
terraform workspace select prod
terraform apply -auto-approve

# Or using eksctl
eksctl create cluster -f infra/kubernetes/cluster.yaml
```

### 2. Install Service Mesh
```bash
# Install Istio
istioctl install -f infra/kubernetes/istio-config.yaml --skip-confirmation

# Enable sidecar injection
kubectl label namespace civic-platform istio-injection=enabled
```

### 3. Deploy Platform
```bash
# Create namespaces
kubectl apply -f infra/kubernetes/namespaces/

# Deploy ArgoCD
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml

# Apply ArgoCD application manifests
kubectl apply -f infra/argocd/

# Or deploy directly:
kubectl apply -f infra/kubernetes/configmaps/
kubectl apply -f infra/kubernetes/services/
kubectl apply -f infra/kubernetes/deployments/
kubectl apply -f infra/kubernetes/hpa.yaml

# Apply network policies
kubectl apply -f infra/security/policies/network-policy.yaml
```

### 4. Database Deployment
```bash
# Deploy TimescaleDB
helm repo add timescale https://charts.timescale.com
helm upgrade --install timescaledb timescale/timescaledb-single \
  --namespace civic-platform \
  --values infra/helm/charts/timescaledb-values.yaml

# Run schema migration
kubectl exec -it timescaledb-0 -- psql -U civic -d civic_singularity \
  -f /schema/database-schemas.sql
```

### 5. Deploy OPA
```bash
kubectl create configmap opa-policies --from-file=infra/security/opa/
kubectl apply -f infra/kubernetes/deployments/opa-deployment.yaml
```

### 6. Deploy Monitoring Stack
```bash
# Prometheus stack with Grafana, Loki, Tempo
helm repo add grafana https://grafana.github.io/helm-charts
helm upgrade --install monitoring grafana/kube-prometheus-stack \
  --namespace monitoring \
  --values infra/monitoring/prometheus/values.yaml

# Configure datasources and dashboards
kubectl apply -f infra/monitoring/grafana/dashboards/
kubectl apply -f infra/monitoring/grafana/datasources/
```

---

## Production Deployment Checklist

- [ ] **Security**
  - [ ] TLS certificates installed and auto-renewing
  - [ ] mTLS enabled in STRICT mode
  - [ ] Network policies applied (default-deny verified)
  - [ ] WAF rules configured
  - [ ] Secrets stored in Vault (not K8s secrets)
  - [ ] Database encryption enabled (TDE)
  - [ ] Audit trail hash chaining verified
  - [ ] OPA policies loaded and tested
  - [ ] MFA enforced for admin roles

- [ ] **Infrastructure**
  - [ ] Multi-AZ deployment across 3 AZs
  - [ ] HPA configured for all services
  - [ ] PDB (Pod Disruption Budgets) in place
  - [ ] Resource requests/limits set
  - [ ] Node auto-repair configured
  - [ ] Cluster autoscaler enabled
  - [ ] PV backed by EBS gp3 with snapshots

- [ ] **Database**
  - [ ] TimescaleDB replication configured
  - [ ] WAL archiving to S3 enabled
  - [ ] Backup schedule configured
  - [ ] Retention policies applied
  - [ ] Connection pooling (PgBouncer) configured
  - [ ] Query performance monitoring set up

- [ ] **Observability**
  - [ ] OpenTelemetry SDK integrated in all services
  - [ ] Prometheus service monitors configured
  - [ ] Grafana dashboards imported and tested
  - [ ] Alert rules configured (PagerDuty/OpsGenie)
  - [ ] Log aggregation (Loki) working
  - [ ] Trace sampling configured
  - [ ] SLO/SLI dashboards created

- [ ] **Reliability**
  - [ ] Readiness and liveness probes configured
  - [ ] Graceful shutdown handling implemented
  - [ ] Circuit breakers configured
  - [ ] Retry with exponential backoff implemented
  - [ ] Rate limiting enforced at gateway
  - [ ] Bulkhead isolation for critical services

- [ ] **Deployment**
  - [ ] ArgoCD sync policy configured (manual for prod)
  - [ ] Rollback procedure documented
  - [ ] Canary deployment strategy configured
  - [ ] Blue-green database migration plan
  - [ ] Feature flags for gradual rollout

---

## Scaling Guidelines

### Horizontal Pod Autoscaling (HPA)
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: infrastructure-svc-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: infrastructure-svc
  minReplicas: 3
  maxReplicas: 30
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
    - type: Resource
      resource:
        name: memory
        target:
          type: Utilization
          averageUtilization: 80
    - type: Pods
      pods:
        metric:
          name: civic_api_request_duration_p99
        target:
          type: AverageValue
          averageValue: "500m"
```

### Database Scaling
- **Read replicas**: Add 1 replica per 10k QPS
- **Write scaling**: Partition by sector/region
- **Connection pooling**: PgBouncer with 200 max connections per pool
- **Storage**: Auto-expand when 80% utilized (500GB increments)

### Kafka Scaling
- **Partitions**: 24 for telemetry, 12 for events, 8 for agent decisions
- **Brokers**: 3 minimum, scale for throughput > 100 MB/s
- **Retention**: Configure per topic (see event streaming architecture)

---

## Monitoring Setup

### Prometheus Configuration
```yaml
# infra/monitoring/prometheus/prometheus.yml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'civic-services'
    kubernetes_sd_configs:
      - role: pod
    relabel_configs:
      - source_labels: [__meta_kubernetes_pod_label_app_kubernetes_io_part_of]
        regex: civic-ai-singularity
        action: keep
      - source_labels: [__meta_kubernetes_pod_label_app_kubernetes_io_component]
        target_label: service

  - job_name: 'civic-telemetry'
    kubernetes_sd_configs:
      - role: pod
    relabel_configs:
      - source_labels: [__meta_kubernetes_pod_annotation_prometheus_io_scrape]
        regex: "true"
        action: keep
      - source_labels: [__address__, __meta_kubernetes_pod_annotation_prometheus_io_port]
        regex: ([^:]+)(?::\d+)?;(\d+)
        replacement: $1:$2
        target_label: __address__
```

### Alert Rules
```yaml
# infra/monitoring/prometheus/alerts.yml
groups:
  - name: civic-platform
    rules:
      - alert: InfrastructureHealthCritical
        expr: civic_infrastructure_health < 0.5
        for: 5m
        labels:
          severity: critical
          service: civic-platform
        annotations:
          summary: "Infrastructure health critical in {{ $labels.sector }}"

      - alert: AgentDecisionFailure
        expr: rate(civic_agent_decisions_total{outcome="failed"}[5m]) > 10
        for: 2m
        labels:
          severity: warning
        annotations:
          summary: "High agent decision failure rate"

      - alert: HighApiLatency
        expr: histogram_quantile(0.95, rate(civic_api_request_duration_seconds_bucket[5m])) > 2
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "P95 API latency exceeds 2 seconds"
```

---

## Backup and Restore Procedures

### Automated Backups
```bash
# Database backup (daily)
pg_dump -h localhost -U civic -d civic_singularity --format=custom \
  --file=/backups/civic_$(date +%Y%m%d).dump

# WAL archiving (continuous)
# Configure in postgresql.conf:
# archive_mode = on
# archive_command = 'aws s3 cp %p s3://civic-backups/wal/%f'

# Encrypt backup
gpg --encrypt --recipient backup-key /backups/civic_$(date +%Y%m%d).dump
aws s3 cp /backups/civic_$(date +%Y%m%d).dump.gpg s3://civic-backups/database/
```

### Restore Procedure
```bash
# Step 1: Identify the backup to restore
aws s3 ls s3://civic-backups/database/

# Step 2: Download and decrypt
aws s3 cp s3://civic-backups/database/civic_20260515.dump.gpg .
gpg --decrypt civic_20260515.dump.gpg > civic_20260515.dump

# Step 3: Restore database
dropdb civic_singularity
createdb civic_singularity
pg_restore -d civic_singularity --clean --if-exists civic_20260515.dump

# Step 4: Verify integrity
psql -d civic_singularity -c "SELECT COUNT(*) FROM civic_governance.audit_trail;"
psql -d civic_singularity -c "SELECT COUNT(*) FROM civic_infrastructure.nodes;"
```

---

## Disaster Recovery Runbook

See [RUNBOOK.md](./RUNBOOK.md) for detailed DR procedures.

### Quick Recovery Steps
```
1. Assess outage scope via monitoring dashboards
2. Execute DNS failover to standby region
3. Promote standby database
4. Validate data integrity (audit hash chain)
5. Scale agent plane to operational capacity
6. Verify all service health checks pass
7. Declare all-clear and notify stakeholders
8. Perform post-mortem analysis
```
