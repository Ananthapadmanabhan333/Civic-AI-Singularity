import time
import uuid
from typing import List, Optional
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException, Path
from pydantic import BaseModel, Field

from .orchestrator import MultiAgentOrchestrator

app = FastAPI(
    title="CIVIC-AI Multi-Agent System",
    description="Autonomous multi-agent orchestration for civic infrastructure",
    version="1.0.0",
)

orchestrator = MultiAgentOrchestrator()
start_time = time.time()


class CommandRequest(BaseModel):
    action: str = Field(..., description="Action to execute")
    params: Optional[dict] = None


class CoordinateRequest(BaseModel):
    goal: str = Field(..., description="Coordination goal")
    context: Optional[dict] = None


class NegotiateRequest(BaseModel):
    resource_type: str = Field(..., description="Type of resource to negotiate")
    amount: float = Field(..., gt=0, description="Requested amount")
    requesting_agent_id: str = Field(..., description="Agent requesting resources")
    urgency: str = Field(default="normal", pattern="^(low|normal|high|critical)$")


class AgentResponse(BaseModel):
    agent_id: str
    name: str
    role: str
    lifecycle: str
    uptime: float
    last_active: float
    performance: dict
    error_count: int
    memory_size: int


class OrchestrationState(BaseModel):
    phase: str
    agent_count: int
    active_agents: int
    failed_agents: int
    pending_tasks: int
    execution_history_count: int
    negotiation_proposals: int
    settled_negotiations: int
    memory_entries: int


class CollectiveIntelligenceResponse(BaseModel):
    total_topics_voted: int
    total_votes_cast: int
    average_consensus: float
    negotiation_settlements: int
    resource_allocation: dict
    collective_memory_size: int
    orchestration_executions: int
    agent_reliability: dict
    average_agent_accuracy: float


class MemoryResponse(BaseModel):
    entries: list
    total_count: int


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "multi-agent-system",
        "agents_online": sum(1 for a in orchestrator.agents.values() if a.lifecycle.value in ("idle", "reasoning", "deciding", "executing", "learning")),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/api/v1/agents")
async def list_agents():
    statuses = orchestrator.get_all_agents_status()
    return {
        "total_agents": len(statuses),
        "agents": statuses,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.post("/api/v1/agents/{agent_id}/command")
async def send_command(agent_id: str, request: CommandRequest):
    result = orchestrator.send_command(agent_id, request.action, request.params)
    if result.get("status") == "error":
        raise HTTPException(status_code=404, detail=result.get("message"))
    return result


@app.get("/api/v1/agents/{agent_id}/status")
async def get_agent_status(agent_id: str):
    status = orchestrator.get_agent_status(agent_id)
    if not status:
        raise HTTPException(status_code=404, detail=f"Agent {agent_id} not found")
    return status


@app.get("/api/v1/agents/orchestration")
async def get_orchestration_state():
    state = orchestrator.get_orchestration_state()
    return OrchestrationState(**{
        "phase": state["phase"],
        "agent_count": state["agent_count"],
        "active_agents": state["active_agents"],
        "failed_agents": state["failed_agents"],
        "pending_tasks": state["pending_tasks"],
        "execution_history_count": state["execution_history_count"],
        "negotiation_proposals": state["negotiation_proposals"],
        "settled_negotiations": state["settled_negotiations"],
        "memory_entries": state["memory_entries"],
    })


@app.post("/api/v1/agents/coordinate")
async def coordinate(request: CoordinateRequest):
    result = orchestrator.orchestrate(request.goal, request.context)
    return result


@app.get("/api/v1/agents/memory")
async def get_collective_memory():
    entries = orchestrator.collective_memory.get_collective_memory()
    return MemoryResponse(
        entries=entries,
        total_count=len(entries),
    )


@app.post("/api/v1/agents/negotiate")
async def negotiate(request: NegotiateRequest):
    if request.requesting_agent_id not in orchestrator.agents:
        raise HTTPException(status_code=404, detail=f"Agent '{request.requesting_agent_id}' not found")
    result = orchestrator.trigger_negotiation(
        resource_type=request.resource_type,
        amount=request.amount,
        requesting_agent_id=request.requesting_agent_id,
        urgency=request.urgency,
    )
    return result


@app.get("/api/v1/agents/collective-intelligence")
async def get_collective_intelligence():
    metrics = orchestrator.get_collective_intelligence_metrics()
    return CollectiveIntelligenceResponse(**metrics)
