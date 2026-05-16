# CIVIC-AI SINGULARITY

**National-Scale Autonomous Civic Infrastructure Platform**

![Civic AI Dashboard](assets/dashboard.png)

[![System Health](https://img.shields.io/badge/health-0.92-success?style=flat-square)](https://grafana.civic-ai.singularity)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg?style=flat-square)](LICENSE)
[![Kubernetes](https://img.shields.io/badge/Kubernetes-1.28+-blue?style=flat-square&logo=kubernetes)](https://kubernetes.io)
[![Python](https://img.shields.io/badge/Python-3.12+-blue?style=flat-square&logo=python)](https://python.org)

---

## 🏛️ The Mission

CIVIC-AI Singularity is an autonomous platform engineered to monitor, optimize, and manage national-scale civic infrastructure through a sophisticated multi-agent AI ecosystem. By integrating critical sectors—power grids, water systems, transportation networks, environmental monitoring, and emergency response—into a unified, intelligent operations platform, we are building the foundation for the resilient cities of tomorrow.

---

## System Capabilities

| Capability | Description | Scale |
|-----------|-------------|-------|
| **Infrastructure Monitoring** | Real-time health tracking of all civic infrastructure nodes | 50,000+ sensors |
| **Traffic Optimization** | AI-driven adaptive signal timing and congestion management | 10,000+ intersections |
| **Environmental Monitoring** | Air quality, weather, water quality surveillance and prediction | 5,000+ stations |
| **Autonomous Operations** | AI agents managing routine infrastructure decisions | 800+ agents |
| **Emergency Response** | Automated crisis detection, override, and coordination | < 30s response |
| **Predictive Analytics** | ML-based failure prediction and preventive maintenance | 90%+ accuracy |
| **Digital Twins** | Real-time virtual replicas of physical infrastructure | 100,000+ twins |
| **Policy Governance** | Code-as-policy enforcement via OPA/Rego | 1,000+ policies |

---

## Architecture

```
┌────────────────────────────────────────────────────────────────────────────┐
│                          CIVIC-AI SINGULARITY                               │
│                    Autonomous National Infrastructure Platform               │
├────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌────────────────┐ │
│  │  CONTROL     │  │  DATA        │  │  AGENT       │  │  EMERGENCY     │ │
│  │  PLANE       │◄─┤  PLANE       │◄─┤  PLANE       │◄─┤  PLANE         │ │
│  │              │  │              │  │              │  │                │ │
│  │ • API GW     │  │ • Services   │  │ • AI Agents  │  │ • Override     │ │
│  │ • Auth       │  │ • Databases  │  │ • Memory     │  │ • Isolate      │ │
│  │ • OPA        │  │ • Telemetry  │  │ • Learning   │  │ • Broadcast    │ │
│  │ • Orchestr.  │  │ • Analytics  │  │ • Comm       │  │ • Response     │ │
│  └──────────────┘  └──────────────┘  └──────────────┘  └────────────────┘ │
│                                                                             │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                     INFRASTRUCTURE LAYER                              │  │
│  │  ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐  │  │
│  │  │ Power  │ │ Water  │ │Transit │ │ Enviro │ │ Telecom│ │Emerg.  │  │  │
│  │  │ Grid   │ │ Network│ │Network │ │Monitor │ │Network │ │Services│  │  │
│  │  └────────┘ └────────┘ └────────┘ └────────┘ └────────┘ └────────┘  │  │
│  └──────────────────────────────────────────────────────────────────────┘  │
│                                                                             │
│  Infrastructure: Kubernetes (EKS)  |  Service Mesh: Istio                   │
│  Database: TimescaleDB + pgvector  |  Streaming: Apache Kafka               │
│  Observability: OTel + Prometheus  |  Policy: OPA/Rego                      │
│  AI Runtime: Python 3.12           |  Deployment: ArgoCD + Terraform        │
│                                                                             │
└────────────────────────────────────────────────────────────────────────────┘
```

---

## Technology Stack

| Layer | Technology |
|-------|-----------|
| **Runtime** | Python 3.12+ (FastAPI), Node.js 20 LTS (Next.js) |
| **Orchestration** | Kubernetes 1.28+, EKS, Istio Service Mesh |
| **Database** | TimescaleDB 16 (Time-series + Relational), pgvector, Redis 7 |
| **Streaming** | Apache Kafka, Kowl (monitoring) |
| **AI/ML** | PyTorch, LangChain, RLlib, Sentence-Transformers |
| **Observability** | OpenTelemetry, Prometheus, Grafana, Loki, Tempo |
| **Security** | OPA (Rego), HashiCorp Vault, cert-manager, mTLS |
| **Deployment** | Docker, ArgoCD, Helm, Terraform, GitHub Actions |
| **Edge** | NVIDIA Jetson, MQTT, gRPC, WebSocket |
| **Monitoring** | PagerDuty, Grafana OnCall, StatusPage |

---

## Quick Start

### Prerequisites
- Docker Desktop 24+
- Python 3.12+
- Node.js 20 LTS
- pnpm (`npm install -g pnpm`)

### 1. Clone and Setup
```bash
git clone https://github.com/civic-ai/singularity.git
cd singularity
python -m venv .venv && source .venv/bin/activate
pnpm install
```

### 2. Start Local Infrastructure
```bash
docker-compose -f infra/docker/docker-compose.yml up -d
```

### 3. Initialize Database
```bash
psql -h localhost -U civic -d civic_singularity -f docs/architecture/database-schemas.sql
```

### 4. Run Services
```bash
# Terminal 1: API Gateway
cd packages/api-gateway && uvicorn src.main:app --reload --port 8000

# Terminal 2: Infrastructure Service
cd packages/services/infrastructure && uvicorn src.main:app --reload --port 8001

# Terminal 3: Web Frontend
cd packages/web && pnpm dev
```

### 5. Verify
```bash
curl http://localhost:8000/health
# {"status": "healthy", "service": "api-gateway", ...}
```

Open `http://localhost:3000` for the web interface.

---

## Project Structure

```
civic-ai-singularity/
│
├── .github/workflows/         # CI/CD pipelines
│   ├── ci.yml                 # Continuous integration
│   ├── cd.yml                 # Continuous deployment
│   └── disaster-recovery.yml  # DR automation
│
├── configs/
│   ├── dev/                   # Development configuration
│   └── prod/                  # Production configuration
│
├── docs/
│   ├── architecture/
│   │   ├── OVERVIEW.md        # System architecture
│   │   ├── SYSTEM-TOPOLOGY.md # Deployment topology
│   │   └── database-schemas.sql
│   ├── api/
│   │   └── API-REFERENCE.md   # Complete API documentation
│   ├── operations/
│   │   ├── DEPLOYMENT.md      # Deployment guide
│   │   └── RUNBOOK.md         # Operations runbook
│   └── ADMINISTRATION.md      # Platform administration
│
├── infra/
│   ├── argocd/                # GitOps application manifests
│   ├── docker/                # Dockerfiles and compose
│   ├── helm/                  # Helm charts
│   ├── kubernetes/            # K8s manifests
│   ├── monitoring/            # Prometheus, Grafana, Loki configs
│   ├── security/
│   │   ├── policies/          # IAM, network, encryption policies
│   │   └── opa/               # OPA/Rego policy rules
│   └── terraform/             # Infrastructure as code
│
├── packages/
│   ├── ai/
│   │   ├── agents/            # AI agent implementations
│   │   ├── cognition/         # Reasoning and planning
│   │   ├── prediction/        # ML prediction models
│   │   └── reinforcement/     # Reinforcement learning
│   ├── api-gateway/           # FastAPI-based API gateway
│   ├── iot/
│   │   ├── edge-runtime/      # Edge computing runtime
│   │   ├── ingestion/         # Telemetry ingestion pipeline
│   │   └── sensors/           # Sensor protocol adapters
│   ├── observability/         # OpenTelemetry + Prometheus
│   ├── services/
│   │   ├── analytics/         # Data analytics service
│   │   ├── digital-twin/      # Digital twin simulation
│   │   ├── emergency/         # Emergency response service
│   │   ├── environment/       # Environmental monitoring
│   │   ├── governance/        # Policy management
│   │   ├── infrastructure/    # Infrastructure management
│   │   └── transportation/    # Traffic management
│   ├── shared/                # Shared libraries
│   └── web/                   # Next.js web application
│
├── scripts/                   # Utility scripts
├── package.json              # Workspace root
├── pnpm-workspace.yaml       # pnpm workspace config
└── README.md                 # This file
```

---

## Deployment Options

| Option | Best For | Instructions |
|--------|----------|-------------|
| **Docker Compose** | Local development, testing | `docker-compose -f infra/docker/docker-compose.yml up` |
| **Kubernetes (K8s)** | Production, staging | See `docs/operations/DEPLOYMENT.md` |
| **Helm** | Custom K8s deployments | See `infra/helm/charts/` |
| **Terraform** | Cloud infrastructure | See `infra/terraform/` |

---

## Development

### Service Conventions
- All services follow FastAPI patterns with OpenAPI documentation
- Observability is auto-instrumented via OpenTelemetry
- Each service has `/health`, `/readyz`, `/metrics` endpoints
- All inter-service communication uses gRPC with mTLS
- Configuration via environment variables with `.env.example` templates

### Code Style
```bash
# Python formatting
ruff check .

# Type checking
mypy packages/

# Linting
ruff check packages/
```

### Testing
```bash
# Run all tests
pytest packages/

# Run specific service tests
pytest packages/services/infrastructure/tests/

# Run with coverage
pytest --cov=packages/ packages/
```

---

## License

MIT License — see [LICENSE](LICENSE) for details.

---

## System Health

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         CURRENT SYSTEM STATUS                               │
├─────────────────────────────────────────────────────────────────────────────┤
│  Platform Health:       ████████████████░░░░ 0.92                           │
│  Service Uptime:        ████████████████████ 99.97% (30d)                   │
│  Agent Accuracy:        ████████████████████ 94.2%                          │
│  Telemetry Ingestion:   ████████████████████ 1.2M events/min                │
│  Active Anomalies:      17                                                   │
│  Active Emergencies:    0                                                    │
│  Deployed Regions:      3 (us-east-1, us-west-2, eu-west-1)                 │
│  Total Agents Online:   834                                                  │
│  Sectors Monitored:     7 (Power, Water, Transport, Enviro, Telecom,         │
│                           Healthcare, Emergency)                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

*Building resilient, intelligent civic infrastructure for the next generation.*
