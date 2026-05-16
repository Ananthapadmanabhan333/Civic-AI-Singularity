import time
import uuid
from typing import Dict, Optional
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .rl_optimizer import RLOptimizer

app = FastAPI(
    title="CIVIC-AI Reinforcement Optimization Service",
    description="RL-based optimization for civic infrastructure",
    version="1.0.0",
)

optimizer = RLOptimizer()
start_time = time.time()


class TrafficOptimizeRequest(BaseModel):
    state: Dict[str, float] = Field(..., description="Traffic state: time, congestion, day, weather")


class GridOptimizeRequest(BaseModel):
    state: Dict[str, float] = Field(..., description="Grid state: load, renewable, hour, season")


class ResourceOptimizeRequest(BaseModel):
    state: Dict[str, float] = Field(..., description="Resource state: demand, supply, urgency, time")


class OptimizeResponse(BaseModel):
    optimization_id: str
    result: dict
    algorithm: str
    processing_time_ms: float


class PolicyResponse(BaseModel):
    policies: dict
    timestamp: str


class MetricsResponse(BaseModel):
    metrics: dict
    timestamp: str


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "reinforcement-optimization",
        "algorithms": ["q_learning", "multi_armed_bandit", "policy_gradient"],
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.post("/api/v1/rl/optimize/traffic", response_model=OptimizeResponse)
async def optimize_traffic(request: TrafficOptimizeRequest):
    required = {"time", "congestion", "day", "weather"}
    if not required.issubset(request.state.keys()):
        raise HTTPException(status_code=400, detail=f"State must contain: {required}")

    start = time.time()
    opt_id = str(uuid.uuid4())
    result = optimizer.optimize_traffic(request.state)
    elapsed = (time.time() - start) * 1000

    return OptimizeResponse(
        optimization_id=opt_id,
        result=result,
        algorithm="q_learning",
        processing_time_ms=round(elapsed, 2),
    )


@app.post("/api/v1/rl/optimize/grid", response_model=OptimizeResponse)
async def optimize_grid(request: GridOptimizeRequest):
    required = {"load", "renewable", "hour", "season"}
    if not required.issubset(request.state.keys()):
        raise HTTPException(status_code=400, detail=f"State must contain: {required}")

    start = time.time()
    opt_id = str(uuid.uuid4())
    result = optimizer.optimize_grid(request.state)
    elapsed = (time.time() - start) * 1000

    return OptimizeResponse(
        optimization_id=opt_id,
        result=result,
        algorithm="multi_armed_bandit",
        processing_time_ms=round(elapsed, 2),
    )


@app.post("/api/v1/rl/optimize/resources", response_model=OptimizeResponse)
async def optimize_resources(request: ResourceOptimizeRequest):
    required = {"demand", "supply", "urgency", "time"}
    if not required.issubset(request.state.keys()):
        raise HTTPException(status_code=400, detail=f"State must contain: {required}")

    start = time.time()
    opt_id = str(uuid.uuid4())
    result = optimizer.optimize_resources(request.state)
    elapsed = (time.time() - start) * 1000

    return OptimizeResponse(
        optimization_id=opt_id,
        result=result,
        algorithm="policy_gradient",
        processing_time_ms=round(elapsed, 2),
    )


@app.get("/api/v1/rl/policy", response_model=PolicyResponse)
async def get_policy():
    return PolicyResponse(
        policies=optimizer.get_policies(),
        timestamp=datetime.now(timezone.utc).isoformat(),
    )


@app.get("/api/v1/rl/metrics", response_model=MetricsResponse)
async def get_metrics():
    return MetricsResponse(
        metrics=optimizer.get_metrics(),
        timestamp=datetime.now(timezone.utc).isoformat(),
    )
