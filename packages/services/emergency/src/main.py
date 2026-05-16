"""
CIVIC-AI SINGULARITY - Emergency Response Service
Real-time emergency management, resource deployment, incident coordination, and response history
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
    title="Emergency Response Service",
    version="1.0.0",
    description="Autonomous emergency response coordination, resource deployment, and incident management",
)

EMERGENCY_TYPES = [
    "fire", "traffic_accident", "medical_emergency", "natural_disaster",
    "hazardous_material", "structural_collapse", "flooding", "power_outage",
    "gas_leak", "civil_disturbance", "rescue_operation", "terrorism_threat",
]

SEVERITY_LEVELS = ["critical", "high", "moderate", "low"]

RESPONSE_UNITS = [
    {"id": "eng_01", "type": "fire_engine", "station": "Station 1", "status": "available", "capacity": 6, "equipment": ["ladder", "hose", "extinguisher", "rescue_tools"]},
    {"id": "eng_02", "type": "fire_engine", "station": "Station 1", "status": "available", "capacity": 6, "equipment": ["hose", "extinguisher", "thermal_camera"]},
    {"id": "eng_03", "type": "fire_engine", "station": "Station 2", "status": "responding", "capacity": 6, "equipment": ["ladder", "hose", "extinguisher"]},
    {"id": "amb_01", "type": "ambulance", "station": "Medical Center", "status": "available", "capacity": 2, "equipment": ["defibrillator", "oxygen", "stretcher"]},
    {"id": "amb_02", "type": "ambulance", "station": "Medical Center", "status": "responding", "capacity": 2, "equipment": ["defibrillator", "oxygen", "stretcher", "trauma_kit"]},
    {"id": "amb_03", "type": "ambulance", "station": "East Clinic", "status": "available", "capacity": 2, "equipment": ["defibrillator", "stretcher"]},
    {"id": "pol_01", "type": "police_unit", "station": "Precinct 1", "status": "available", "capacity": 2, "equipment": ["radio", "bodycam", "traffic_control"]},
    {"id": "pol_02", "type": "police_unit", "station": "Precinct 2", "status": "responding", "capacity": 2, "equipment": ["radio", "bodycam"]},
    {"id": "haz_01", "type": "hazmat_team", "station": "Special Operations", "status": "available", "capacity": 4, "equipment": ["protective_suits", "decontamination", "detectors"]},
    {"id": "res_01", "type": "rescue_team", "station": "Search & Rescue", "status": "available", "capacity": 6, "equipment": ["rope", "cutter", "drone", "thermal_camera"]},
    {"id": "cmd_01", "type": "command_unit", "station": "Emergency HQ", "status": "available", "capacity": 8, "equipment": ["communications", "drone_control", "gis"]},
]

ACTIVE_EMERGENCIES = [
    {
        "id": "emerg_001", "type": "traffic_accident", "severity": "high",
        "location": {"lat": 40.7128, "lng": -74.0060, "address": "Intersection of Main St & Broadway"},
        "description": "Multi-vehicle collision with injuries",
        "status": "responding", "responders": ["eng_01", "amb_01", "pol_01"],
        "reported_at": str(time.time() - 300), "eta_seconds": 180,
        "affected_population": 0, "containment_pct": 35,
    },
    {
        "id": "emerg_002", "type": "fire", "severity": "critical",
        "location": {"lat": 40.7282, "lng": -73.7949, "address": "42 Industrial Road, Sector 7"},
        "description": "Structure fire in industrial warehouse, possible hazardous materials",
        "status": "en_route", "responders": ["eng_03", "amb_02", "haz_01", "pol_02"],
        "reported_at": str(time.time() - 120), "eta_seconds": 300,
        "affected_population": 250, "containment_pct": 10,
    },
]


class EmergencyDeclareRequest(BaseModel):
    emergency_type: str
    severity: str = "high"
    location_lat: float = Field(..., ge=-90, le=90)
    location_lng: float = Field(..., ge=-180, le=180)
    address: str = ""
    description: str
    affected_population: int = 0
    auto_dispatch: bool = True


class CoordinateRequest(BaseModel):
    emergency_id: str
    unit_ids: list[str]
    command: str
    params: dict = {}


def _deploy_resources(emergency_id: str, severity: str, emergency_type: str, count: int) -> list[dict]:
    available = [u for u in RESPONSE_UNITS if u["status"] == "available"]
    random.shuffle(available)
    deployed = []
    for unit in available[:count]:
        eta = random.randint(60, 600)
        deployed.append({
            "unit_id": unit["id"],
            "type": unit["type"],
            "station": unit["station"],
            "equipment": unit["equipment"],
            "eta_seconds": eta,
            "status": "dispatched",
        })
    return deployed


def _simulate_response_history(limit: int = 50) -> list[dict]:
    incidents = []
    for i in range(limit):
        etype = random.choice(EMERGENCY_TYPES)
        sev = random.choice(SEVERITY_LEVELS)
        resolved_time = random.uniform(300, 7200)
        incidents.append({
            "incident_id": f"hist_{uuid.uuid4().hex[:8]}",
            "type": etype,
            "severity": sev,
            "location": {"lat": 40.7 + random.uniform(-0.05, 0.05), "lng": -74.0 + random.uniform(-0.05, 0.05)},
            "response_time_seconds": int(random.uniform(60, 600)),
            "resolution_time_seconds": int(resolved_time),
            "units_deployed": random.randint(2, 8),
            "personnel_deployed": random.randint(4, 20),
            "status": "resolved",
            "outcome": random.choice(["contained", "resolved", "controlled", "managed"]),
            "timestamp": str(time.time() - random.uniform(0, 604800)),
        })
    incidents.sort(key=lambda x: x["timestamp"], reverse=True)
    return incidents[:limit]


@app.get("/health")
async def health_check():
    return {"service": "emergency-response", "status": "operational", "version": "1.0.0"}


@app.get("/api/v1/emergency/active")
async def get_active_emergencies():
    emergencies = ACTIVE_EMERGENCIES
    total_responders = sum(len(e["responders"]) for e in emergencies)
    # Simulate evolving status
    updated = []
    for e in emergencies:
        e_copy = dict(e)
        elapsed = time.time() - float(e["reported_at"])
        e_copy["elapsed_seconds"] = int(elapsed)
        if e_copy["status"] == "responding":
            e_copy["containment_pct"] = min(100, e["containment_pct"] + int(elapsed / 10))
            if e_copy["containment_pct"] >= 90:
                e_copy["status"] = "containing"
        elif e_copy["status"] == "en_route":
            e_copy["eta_seconds"] = max(0, e["eta_seconds"] - int(elapsed))
            if e_copy["eta_seconds"] <= 0:
                e_copy["status"] = "arrived"
        updated.append(e_copy)
    return {
        "active_emergencies": len(updated),
        "total_responders_deployed": total_responders,
        "emergencies": updated,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/emergency/resources")
async def get_emergency_resources():
    units = RESPONSE_UNITS
    available = [u for u in units if u["status"] == "available"]
    responding = [u for u in units if u["status"] == "responding"]
    by_type = {}
    for u in units:
        by_type.setdefault(u["type"], {"total": 0, "available": 0, "responding": 0})
        by_type[u["type"]]["total"] += 1
        if u["status"] == "available":
            by_type[u["type"]]["available"] += 1
        else:
            by_type[u["type"]]["responding"] += 1
    return {
        "total_units": len(units),
        "available_units": len(available),
        "responding_units": len(responding),
        "readiness_pct": round(len(available) / len(units) * 100, 1) if units else 0,
        "by_type": by_type,
        "units": units,
        "timestamp": str(time.time()),
    }


@app.post("/api/v1/emergency/declare")
async def declare_emergency(request: EmergencyDeclareRequest):
    emerg_id = f"emerg_{uuid.uuid4().hex[:8]}"
    resource_count = {"critical": 6, "high": 4, "moderate": 3, "low": 2}
    num_units = resource_count.get(request.severity, 3)
    deployed = _deploy_resources(emerg_id, request.severity, request.emergency_type, num_units)
    response_plan = {
        "phase_1": "Initial assessment and scene safety",
        "phase_2": "Resource deployment and containment",
        "phase_3": "Incident management and resolution",
        "phase_4": "Recovery and investigation",
    }
    return {
        "status": "declared",
        "emergency_id": emerg_id,
        "type": request.emergency_type,
        "severity": request.severity,
        "location": {"lat": request.location_lat, "lng": request.location_lng, "address": request.address},
        "description": request.description,
        "affected_population": request.affected_population,
        "response_plan": response_plan,
        "resources_deployed": deployed,
        "coordination_channels": [
            {"channel": "emergency_radio", "frequency": "142.800 MHz"},
            {"channel": "incident_command", "id": f"ic_{emerg_id}"},
            {"channel": "traffic_control", "zone": f"tc_{emerg_id}"},
            {"channel": "public_broadcast", "system": "emergency_alert_system"},
        ],
        "estimated_response_time_min": round(np.mean([d["eta_seconds"] for d in deployed]) / 60, 1) if deployed else 0,
        "timestamp": str(time.time()),
    }


@app.post("/api/v1/emergency/coordinate")
async def coordinate_response(request: CoordinateRequest):
    emergency = None
    for e in ACTIVE_EMERGENCIES:
        if e["id"] == request.emergency_id:
            emergency = e
            break
    if not emergency:
        emergency = {"id": request.emergency_id, "type": "unknown", "severity": "moderate"}
    unit_updates = []
    for uid in request.unit_ids:
        unit_updates.append({
            "unit_id": uid,
            "command": request.command,
            "status": "acknowledged",
            "new_position": {
                "lat": emergency.get("location", {}).get("lat", 40.7) + random.uniform(-0.005, 0.005),
                "lng": emergency.get("location", {}).get("lng", -74.0) + random.uniform(-0.005, 0.005),
            },
            "eta_adjusted_s": random.randint(30, 300),
        })
    return {
        "status": "coordination_applied",
        "coordination_id": f"coord_{uuid.uuid4().hex[:8]}",
        "emergency_id": request.emergency_id,
        "units_coordinated": len(unit_updates),
        "command": request.command,
        "params": request.params,
        "unit_updates": unit_updates,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/emergency/history")
async def get_emergency_history(limit: int = 50):
    history = _simulate_response_history(limit)
    total_incidents = len(history)
    avg_response_time = int(np.mean([h["response_time_seconds"] for h in history])) if history else 0
    avg_resolution_time = int(np.mean([h["resolution_time_seconds"] for h in history])) if history else 0
    by_type = {}
    for h in history:
        by_type[h["type"]] = by_type.get(h["type"], 0) + 1
    return {
        "total_incidents": total_incidents,
        "average_response_time_seconds": avg_response_time,
        "average_resolution_time_seconds": avg_resolution_time,
        "total_units_deployed": sum(h["units_deployed"] for h in history),
        "total_personnel_deployed": sum(h["personnel_deployed"] for h in history),
        "incidents_by_type": by_type,
        "history": history,
        "timestamp": str(time.time()),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8007)
