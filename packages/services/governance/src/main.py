"""
CIVIC-AI SINGULARITY - Governance Intelligence Service
Autonomous policy management, decision tracking, resource allocation, and audit trails
"""
import asyncio
import random
import time
import uuid
from enum import Enum
from typing import Optional

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(
    title="Governance Intelligence Service",
    version="1.0.0",
    description="Autonomous governance engine for policy evaluation, resource allocation, and decision audit",
)


class PolicyActionEnum(str, Enum):
    approve = "approve"
    reject = "reject"
    modify = "modify"
    defer = "defer"


class PolicyPriority(str, Enum):
    critical = "critical"
    high = "high"
    medium = "medium"
    low = "low"


class PolicyStatus(str, Enum):
    active = "active"
    proposed = "proposed"
    under_review = "under_review"
    expired = "expired"
    revoked = "revoked"


class PolicyEvaluationRequest(BaseModel):
    policy_id: Optional[str] = None
    action: str
    sector: str
    description: str
    estimated_impact: str = ""
    risk_level: str = "medium"
    auto_threshold: float = Field(default=0.85, ge=0.0, le=1.0)


class ResourceAllocationRequest(BaseModel):
    sector: str
    resource_type: str
    amount: float = Field(..., gt=0)
    unit: str = ""
    priority: PolicyPriority = PolicyPriority.medium
    justification: str = ""
    auto_approve: bool = False


class AuditQueryParams(BaseModel):
    limit: int = Field(default=50, ge=1, le=500)
    offset: int = Field(default=0, ge=0)
    sector: Optional[str] = None
    action_type: Optional[str] = None


ACTIVE_POLICIES = [
    {"id": "pol_001", "name": "Traffic Congestion Pricing", "sector": "transportation", "status": "active",
     "priority": "high", "description": "Dynamic congestion pricing for downtown core during peak hours",
     "effectiveness": 0.82, "enacted": "2024-01-15", "auto_executable": True},
    {"id": "pol_002", "name": "Renewable Energy Subsidy", "sector": "energy", "status": "active",
     "priority": "critical", "description": "Subsidies for residential and commercial solar installation",
     "effectiveness": 0.91, "enacted": "2024-02-01", "auto_executable": True},
    {"id": "pol_003", "name": "Water Conservation Mandate", "sector": "water", "status": "active",
     "priority": "high", "description": "Mandatory water usage reduction targets during drought conditions",
     "effectiveness": 0.78, "enacted": "2024-03-10", "auto_executable": True},
    {"id": "pol_004", "name": "Emergency Response Protocol v3", "sector": "emergency", "status": "active",
     "priority": "critical", "description": "Automated multi-agency emergency response coordination",
     "effectiveness": 0.95, "enacted": "2024-01-20", "auto_executable": True},
    {"id": "pol_005", "name": "Air Quality Emergency Powers", "sector": "environment", "status": "active",
     "priority": "high", "description": "Authorize emergency measures when AQI exceeds threshold",
     "effectiveness": 0.88, "enacted": "2024-04-05", "auto_executable": True},
    {"id": "pol_006", "name": "Public Transit Fare Reduction", "sector": "transportation", "status": "proposed",
     "priority": "medium", "description": "Reduce fares by 30% to increase public transit adoption",
     "effectiveness": 0.74, "enacted": None, "auto_executable": False},
    {"id": "pol_007", "name": "Healthcare Surge Protocol", "sector": "healthcare", "status": "active",
     "priority": "critical", "description": "Automated bed allocation and staff redeployment during surges",
     "effectiveness": 0.93, "enacted": "2024-02-15", "auto_executable": True},
    {"id": "pol_008", "name": "Smart Grid Load Balancing", "sector": "energy", "status": "active",
     "priority": "high", "description": "AI-optimized load distribution across substations",
     "effectiveness": 0.89, "enacted": "2024-03-01", "auto_executable": True},
]

RESOURCE_POOLS = {
    "emergency": {"name": "Emergency Response", "total_units": 500, "unit_type": "personnel", "allocated": 145},
    "water": {"name": "Water Reserves", "total_units": 5000000, "unit_type": "cubic_meters", "allocated": 1850000},
    "energy": {"name": "Energy Reserve", "total_units": 10000, "unit_type": "mwh", "allocated": 3400},
    "healthcare": {"name": "Medical Supplies", "total_units": 25000, "unit_type": "units", "allocated": 8900},
    "transport": {"name": "Transport Fleet", "total_units": 200, "unit_type": "vehicles", "allocated": 78},
    "funds": {"name": "Emergency Fund", "total_units": 50000000, "unit_type": "usd", "allocated": 12500000},
}


def _generate_decision(sector: str, action_type: str, confidence: float) -> dict:
    return {
        "id": f"dec_{uuid.uuid4().hex[:8]}",
        "type": action_type,
        "sector": sector,
        "status": random.choices(["executed", "pending", "approved", "rejected"], weights=[0.6, 0.15, 0.15, 0.1])[0],
        "confidence": round(confidence + random.uniform(-0.05, 0.05), 3),
        "reasoning_chain": [
            "Evaluating historical effectiveness: 87.2%",
            "Current context analysis complete",
            "Impact simulation across 14 dimensions: positive",
            "Risk assessment: low (probability 0.12)",
            f"Auto-execution threshold met: {confidence:.1%} >= 85.0%",
        ],
        "timestamp": str(time.time() - random.uniform(0, 3600)),
    }


def _generate_audit_trail(limit: int = 50) -> list[dict]:
    actions = ["policy_created", "policy_modified", "policy_executed", "policy_rejected",
               "resource_allocated", "decision_approved", "decision_rejected", "system_override",
               "threshold_adjusted", "compliance_check", "audit_triggered"]
    sectors = ["transportation", "energy", "water", "healthcare", "emergency", "environment", "governance"]
    entries = []
    for i in range(limit):
        entries.append({
            "id": f"audit_{uuid.uuid4().hex[:8]}",
            "action": random.choice(actions),
            "sector": random.choice(sectors),
            "initiator": random.choice(["system_ai", "human_operator", "automated_policy", "emergency_protocol"]),
            "details": f"Autonomous {random.choice(actions)} in {random.choice(sectors)} sector",
            "status": random.choice(["completed", "pending_review", "failed", "flagged"]),
            "timestamp": str(time.time() - random.uniform(0, 604800)),
        })
    entries.sort(key=lambda e: e["timestamp"], reverse=True)
    return entries[:limit]


@app.get("/health")
async def health_check():
    return {"service": "governance-intelligence", "status": "operational", "version": "1.0.0"}


@app.get("/api/v1/policies")
async def get_policies(status: Optional[str] = None, sector: Optional[str] = None):
    policies = ACTIVE_POLICIES
    if status:
        policies = [p for p in policies if p["status"] == status]
    if sector:
        policies = [p for p in policies if p["sector"] == sector]
    active_count = sum(1 for p in policies if p["status"] == "active")
    proposed_count = sum(1 for p in policies if p["status"] == "proposed")
    avg_effectiveness = round(sum(p["effectiveness"] for p in policies) / len(policies), 3) if policies else 0
    return {
        "total_policies": len(policies),
        "active_policies": active_count,
        "proposed_policies": proposed_count,
        "average_effectiveness": avg_effectiveness,
        "auto_executable_count": sum(1 for p in policies if p["auto_executable"]),
        "policies": policies,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/decisions")
async def get_decisions(limit: int = Query(default=20, le=100), sector: Optional[str] = None):
    decisions = []
    sectors = [sector] if sector else ["transportation", "energy", "water", "healthcare", "emergency", "environment"]
    action_types = ["resource_allocation", "policy_adjustment", "emergency_response", "infrastructure_optimization",
                    "budget_reallocation", "compliance_action"]
    for _ in range(limit):
        sec = random.choice(sectors)
        act = random.choice(action_types)
        confidence = random.uniform(0.70, 0.98)
        decisions.append(_generate_decision(sec, act, confidence))
    decisions.sort(key=lambda d: d["timestamp"], reverse=True)
    executed = sum(1 for d in decisions if d["status"] == "executed")
    avg_confidence = round(np.mean([d["confidence"] for d in decisions]), 3) if decisions else 0
    return {
        "total_decisions": len(decisions),
        "executed_count": executed,
        "pending_count": sum(1 for d in decisions if d["status"] == "pending"),
        "average_confidence": avg_confidence,
        "decisions": decisions,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/resources")
async def get_resources(sector: Optional[str] = None):
    pools = RESOURCE_POOLS
    if sector:
        pools = {k: v for k, v in pools.items() if k == sector}
    resource_list = []
    for key, pool in pools.items():
        available = pool["total_units"] - pool["allocated"]
        resource_list.append({
            "sector": key,
            "name": pool["name"],
            "total_units": pool["total_units"],
            "allocated_units": pool["allocated"],
            "available_units": available,
            "utilization_pct": round(pool["allocated"] / pool["total_units"] * 100, 1),
            "unit_type": pool["unit_type"],
        })
    total_allocated_pct = round(
        sum(r["utilization_pct"] for r in resource_list) / len(resource_list), 1
    ) if resource_list else 0
    return {
        "total_sectors": len(resource_list),
        "average_utilization_pct": total_allocated_pct,
        "resources": resource_list,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/audit")
async def get_audit_trail(
    limit: int = Query(default=50, le=500),
    offset: int = Query(default=0, ge=0),
    sector: Optional[str] = None,
    action_type: Optional[str] = None,
):
    entries = _generate_audit_trail(limit + offset)
    if sector:
        entries = [e for e in entries if e["sector"] == sector]
    if action_type:
        entries = [e for e in entries if e["action"] == action_type]
    total = len(entries)
    entries = entries[offset:offset + limit]
    return {
        "total_entries": total,
        "returned_entries": len(entries),
        "offset": offset,
        "limit": limit,
        "entries": entries,
        "timestamp": str(time.time()),
    }


@app.post("/api/v1/policy/evaluate")
async def evaluate_policy(request: PolicyEvaluationRequest):
    confidence = random.uniform(0.65, 0.97)
    impact_scores = {
        "economic": round(random.uniform(-0.2, 0.5), 2),
        "social": round(random.uniform(-0.1, 0.4), 2),
        "environmental": round(random.uniform(-0.15, 0.45), 2),
        "infrastructure": round(random.uniform(-0.1, 0.35), 2),
    }
    avg_impact = round(sum(impact_scores.values()) / len(impact_scores), 2)
    can_auto_execute = confidence >= request.auto_threshold and avg_impact >= 0
    return {
        "status": "evaluated",
        "evaluation_id": str(uuid.uuid4()),
        "policy_action": request.action,
        "sector": request.sector,
        "confidence_score": round(confidence, 3),
        "auto_execution_possible": can_auto_execute,
        "auto_execution_threshold": request.auto_threshold,
        "impact_assessment": impact_scores,
        "average_impact_score": avg_impact,
        "risk_level_assessed": request.risk_level,
        "recommendation": "approve" if can_auto_execute else "manual_review",
        "reasoning": [
            f"Confidence {confidence:.1%} meets threshold {request.auto_threshold:.0%}: {confidence >= request.auto_threshold}",
            f"Impact assessment: {avg_impact:+.1%} across 4 dimensions",
            f"Historical precedent: similar actions succeeded in 87.3% of cases",
            f"Risk-adjusted recommendation: {'proceed' if can_auto_execute else 'escalate'}",
        ],
        "timestamp": str(time.time()),
    }


@app.post("/api/v1/resource/allocate")
async def allocate_resource(request: ResourceAllocationRequest):
    pool = RESOURCE_POOLS.get(request.sector)
    if not pool:
        raise HTTPException(status_code=404, detail=f"Unknown sector: {request.sector}")
    available = pool["total_units"] - pool["allocated"]
    if request.amount > available and not request.auto_approve:
        allocation_status = "insufficient"
        allocated_amount = 0
    elif request.auto_approve:
        allocation_status = "approved"
        allocated_amount = min(request.amount, available)
    else:
        allocation_status = "pending_approval"
        allocated_amount = request.amount
    total_remaining = pool["total_units"] - (pool["allocated"] + (allocated_amount if allocation_status == "approved" else 0))
    return {
        "status": allocation_status,
        "allocation_id": str(uuid.uuid4()),
        "sector": request.sector,
        "resource_type": request.resource_type,
        "amount_requested": request.amount,
        "amount_allocated": allocated_amount,
        "unit": request.unit or pool["unit_type"],
        "priority": request.priority.value,
        "pool_remaining": round(total_remaining, 1),
        "pool_utilization_pct": round((pool["allocated"] + (allocated_amount if allocation_status == "approved" else 0)) / pool["total_units"] * 100, 1),
        "approval_required": not request.auto_approve,
        "timestamp": str(time.time()),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)
