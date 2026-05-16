"""
CIVIC-AI SINGULARITY - Digital Twin Service
Real-time city simulation, entity management, simulation control, and state synchronization
"""
import asyncio
import math
import random
import time
import uuid
from enum import Enum
from typing import Optional

import numpy as np
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="Digital Twin Service",
    version="1.0.0",
    description="Real-time digital twin simulation engine for smart city infrastructure",
)

SIMULATION_STATE = {
    "status": "running",
    "speed": 1.0,
    "started_at": time.time() - 86400,
    "simulation_time": 0.0,
    "tick_rate": 60,
    "active_layers": ["infrastructure", "traffic", "environment", "population", "utilities"],
}

ENTITY_TYPES = {
    "building": {"count": 2450, "description": "Commercial and residential buildings"},
    "vehicle": {"count": 3200, "description": "Active vehicles in simulation"},
    "person": {"count": 1500, "description": "Simulated citizen agents"},
    "road_segment": {"count": 680, "description": "Road network segments"},
    "intersection": {"count": 320, "description": "Road intersections and signals"},
    "transit_stop": {"count": 210, "description": "Public transit stops and stations"},
    "utility_node": {"count": 85, "description": "Power, water, waste nodes"},
    "green_space": {"count": 27, "description": "Parks and green areas"},
}


class SimulationControlAction(str, Enum):
    play = "play"
    pause = "pause"
    reset = "reset"
    set_speed = "set_speed"
    step = "step"


class SimulationRequest(BaseModel):
    scenario: str = "current_state"
    duration_seconds: int = Field(default=300, ge=10, le=86400)
    speed_multiplier: float = Field(default=1.0, ge=0.1, le=100.0)
    layers: list[str] = ["infrastructure", "traffic", "environment"]
    parameters: dict = {}


class ControlRequest(BaseModel):
    action: SimulationControlAction
    speed: Optional[float] = Field(default=None, ge=0.1, le=100.0)
    layers: Optional[list[str]] = None


class EntityQuery(BaseModel):
    type: Optional[str] = None
    region: Optional[str] = None
    status: Optional[str] = None
    limit: int = Field(default=50, ge=1, le=500)
    offset: int = Field(default=0, ge=0)


def _update_simulation_time():
    elapsed = time.time() - SIMULATION_STATE["started_at"]
    SIMULATION_STATE["simulation_time"] = elapsed * SIMULATION_STATE["speed"]


def _generate_entities(entity_type: str, count: int) -> list[dict]:
    entities = []
    regions = ["downtown", "north", "south", "east", "west", "industrial", "suburbs"]
    for i in range(min(count, 100)):
        eid = f"{entity_type}_{uuid.uuid4().hex[:6]}"
        entity = {
            "id": eid,
            "type": entity_type,
            "region": random.choice(regions),
        }
        if entity_type == "building":
            entity.update({
                "height_m": random.randint(5, 150),
                "floors": random.randint(1, 40),
                "usage": random.choice(["residential", "commercial", "industrial", "government", "mixed"]),
                "occupants": random.randint(0, 500),
                "energy_consumption_kwh": round(random.uniform(50, 5000), 1),
                "status": random.choice(["active", "active", "active", "maintenance", "vacant"]),
            })
        elif entity_type == "vehicle":
            entity.update({
                "speed_kmh": round(random.uniform(0, 80), 1),
                "type": random.choice(["car", "truck", "bus", "motorcycle", "emergency"]),
                "occupants": random.randint(1, 4),
                "heading_deg": random.randint(0, 359),
                "on_route": random.choice([True, False]),
            })
        elif entity_type == "person":
            entity.update({
                "age": random.randint(1, 90),
                "activity": random.choice(["commuting", "working", "shopping", "leisure", "education"]),
                "mode": random.choice(["walking", "driving", "transit", "cycling"]),
                "destination_type": random.choice(["work", "home", "school", "shop", "recreation"]),
            })
        else:
            entity.update({
                "status": random.choice(["active", "active", "active", "inactive"]),
                "last_updated": str(time.time() - random.uniform(0, 300)),
            })
        entities.append(entity)
    return entities


def _get_simulation_metrics() -> dict:
    layers = SIMULATION_STATE["active_layers"]
    total_entities = sum(v["count"] for v in ENTITY_TYPES.values())
    active_entities = int(total_entities * random.uniform(0.85, 0.98))
    return {
        "total_entities": total_entities,
        "active_entities": active_entities,
        "entity_types": len(ENTITY_TYPES),
        "active_layers": len(layers),
        "layers": layers,
        "tick_rate": SIMULATION_STATE["tick_rate"],
        "simulation_speed": SIMULATION_STATE["speed"],
        "triangle_count": random.randint(2000000, 2800000),
        "memory_usage_mb": random.randint(1500, 2500),
        "fps": random.randint(45, 65),
        "physics_steps": random.randint(100000, 500000),
    }


@app.get("/health")
async def health_check():
    return {"service": "digital-twin", "status": "operational" if SIMULATION_STATE["status"] == "running" else SIMULATION_STATE["status"], "version": "1.0.0"}


@app.get("/api/v1/twin/state")
async def get_twin_state():
    _update_simulation_time()
    metrics = _get_simulation_metrics()
    return {
        "simulation_id": "twin_main_01",
        "status": SIMULATION_STATE["status"],
        "speed": SIMULATION_STATE["speed"],
        "uptime_seconds": round(time.time() - SIMULATION_STATE["started_at"], 1),
        "simulation_time": round(SIMULATION_STATE["simulation_time"], 1),
        "metrics": metrics,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/twin/entities")
async def get_twin_entities(
    type: Optional[str] = None,
    region: Optional[str] = None,
    status: Optional[str] = None,
    limit: int = 50,
    offset: int = 0,
):
    _update_simulation_time()
    entity_summary = []
    for etype, info in ENTITY_TYPES.items():
        entity_summary.append({
            "type": etype,
            "count": info["count"],
            "description": info["description"],
            "sample": _generate_entities(etype, 3),
        })
    if type:
        entity_summary = [e for e in entity_summary if e["type"] == type]
    total_counts = {}
    for e in entity_summary:
        total_counts[e["type"]] = e["count"]
    return {
        "total_entity_types": len(entity_summary),
        "total_entity_count": sum(v["count"] for v in ENTITY_TYPES.values()),
        "entity_types": entity_summary,
        "counts_by_type": total_counts,
        "timestamp": str(time.time()),
    }


@app.post("/api/v1/twin/simulate")
async def run_simulation(request: SimulationRequest):
    scenario_templates = {
        "current_state": "Normal baseline simulation",
        "rush_hour": "Peak traffic conditions with increased vehicle density",
        "emergency_evacuation": "Mass evacuation scenario with emergency routing",
        "weather_event": "Severe weather impact on infrastructure",
        "grid_failure": "Simulated power grid cascade failure",
        "water_crisis": "Water distribution disruption scenario",
        "infrastructure_upgrade": "Testing infrastructure changes in safe environment",
    }
    scenario_desc = scenario_templates.get(request.scenario, f"Custom scenario: {request.scenario}")
    sim_id = f"sim_{uuid.uuid4().hex[:12]}"
    steps = min(request.duration_seconds, 86400) * 10
    events_generated = random.randint(steps // 100, steps // 10)
    return {
        "status": "simulation_started",
        "simulation_id": sim_id,
        "scenario": request.scenario,
        "description": scenario_desc,
        "duration_seconds": request.duration_seconds,
        "speed_multiplier": request.speed_multiplier,
        "simulated_steps": steps,
        "layers_active": request.layers,
        "estimated_events": events_generated,
        "parameters": request.parameters,
        "timestamp": str(time.time()),
    }


@app.post("/api/v1/twin/control")
async def control_simulation(request: ControlRequest):
    global SIMULATION_STATE
    action = request.action

    if action == SimulationControlAction.play:
        if SIMULATION_STATE["status"] == "paused":
            SIMULATION_STATE["started_at"] = time.time() - (SIMULATION_STATE["simulation_time"] / max(SIMULATION_STATE["speed"], 0.1))
        SIMULATION_STATE["status"] = "running"

    elif action == SimulationControlAction.pause:
        _update_simulation_time()
        SIMULATION_STATE["status"] = "paused"

    elif action == SimulationControlAction.reset:
        SIMULATION_STATE["status"] = "running"
        SIMULATION_STATE["speed"] = 1.0
        SIMULATION_STATE["simulation_time"] = 0.0
        SIMULATION_STATE["started_at"] = time.time()

    elif action == SimulationControlAction.set_speed:
        if request.speed is None:
            raise HTTPException(status_code=400, detail="speed required for set_speed action")
        _update_simulation_time()
        SIMULATION_STATE["speed"] = request.speed

    elif action == SimulationControlAction.step:
        step_duration = 1.0 / SIMULATION_STATE["tick_rate"]
        SIMULATION_STATE["simulation_time"] += step_duration

    if request.layers:
        SIMULATION_STATE["active_layers"] = request.layers

    return {
        "status": f"action_{action.value}_completed",
        "simulation_state": SIMULATION_STATE["status"],
        "current_speed": SIMULATION_STATE["speed"],
        "simulation_time": round(SIMULATION_STATE["simulation_time"], 1),
        "active_layers": SIMULATION_STATE["active_layers"],
        "timestamp": str(time.time()),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8006)
