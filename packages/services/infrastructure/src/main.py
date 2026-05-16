"""
CIVIC-AI SINGULARITY - Infrastructure Intelligence Service
Smart grid, water distribution, waste management, and healthcare infrastructure monitoring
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
    title="Infrastructure Intelligence Service",
    version="1.0.0",
    description="Real-time infrastructure monitoring, anomaly detection, and optimization engine",
)

GRID_SUBSTATIONS = [
    {"id": "sub_01", "name": "Northern Substation", "region": "north", "capacity_mw": 850},
    {"id": "sub_02", "name": "Southern Substation", "region": "south", "capacity_mw": 720},
    {"id": "sub_03", "name": "Eastern Substation", "region": "east", "capacity_mw": 640},
    {"id": "sub_04", "name": "Western Substation", "region": "west", "capacity_mw": 780},
    {"id": "sub_05", "name": "Central Substation", "region": "central", "capacity_mw": 920},
    {"id": "sub_06", "name": "Industrial Substation", "region": "industrial", "capacity_mw": 1100},
]

WATER_ZONES = [
    {"id": "zone_a", "name": "Zone A - Residential North", "population": 125000},
    {"id": "zone_b", "name": "Zone B - Commercial District", "population": 85000},
    {"id": "zone_c", "name": "Zone C - Industrial Park", "population": 42000},
    {"id": "zone_d", "name": "Zone D - Residential South", "population": 98000},
    {"id": "zone_e", "name": "Zone E - Suburbs", "population": 156000},
]

WASTE_FACILITIES = [
    {"id": "wf_01", "name": "North Processing Plant", "type": "recycling", "capacity_tpd": 450},
    {"id": "wf_02", "name": "South Landfill", "type": "landfill", "capacity_tpd": 620},
    {"id": "wf_03", "name": "East Incineration Plant", "type": "incineration", "capacity_tpd": 380},
    {"id": "wf_04", "name": "West Composting Facility", "type": "composting", "capacity_tpd": 280},
]

HOSPITALS = [
    {"id": "hosp_01", "name": "General Hospital", "beds": 850, "region": "central"},
    {"id": "hosp_02", "name": "University Medical Center", "beds": 620, "region": "north"},
    {"id": "hosp_03", "name": "Community Hospital East", "beds": 320, "region": "east"},
    {"id": "hosp_04", "name": "Trauma Center South", "beds": 480, "region": "south"},
    {"id": "hosp_05", "name": "Specialty Hospital", "beds": 200, "region": "west"},
]


class OptimizationTarget(str, Enum):
    load_balancing = "load_balancing"
    efficiency = "efficiency"
    cost_reduction = "cost_reduction"
    renewable_maximization = "renewable_maximization"
    stability = "stability"


class GridOptimizationRequest(BaseModel):
    target: OptimizationTarget = OptimizationTarget.load_balancing
    substations: Optional[list[str]] = None
    constraints: dict = {}
    time_horizon_hours: int = Field(default=24, ge=1, le=168)


class AnomalyDetectionRequest(BaseModel):
    sector: str
    metric: str
    values: list[float] = []
    sensitivity: float = Field(default=2.0, ge=0.5, le=5.0)
    window_size: int = Field(default=10, ge=3, le=100)


class InfrastructureReportRequest(BaseModel):
    sector: str
    report_type: str
    time_range_hours: int = 24
    include_forecast: bool = False


def _simulate_grid_load() -> list[dict]:
    base_load = 3400
    results = []
    for sub in GRID_SUBSTATIONS:
        load_factor = random.uniform(0.55, 0.92)
        load_mw = round(sub["capacity_mw"] * load_factor, 1)
        freq = 50.0 + random.uniform(-0.08, 0.08)
        voltage = 220 + random.uniform(-4, 4)
        temp_c = 45 + random.uniform(-10, 20)
        results.append({
            "id": sub["id"],
            "name": sub["name"],
            "region": sub["region"],
            "load_mw": load_mw,
            "capacity_mw": sub["capacity_mw"],
            "utilization_pct": round(load_factor * 100, 1),
            "frequency_hz": round(freq, 3),
            "voltage_kv": round(voltage, 1),
            "temperature_c": round(temp_c, 1),
            "status": "normal" if load_factor < 0.85 else "elevated" if load_factor < 0.95 else "critical",
        })
    return results


def _simulate_water_flow() -> list[dict]:
    results = []
    for zone in WATER_ZONES:
        flow = 500 + random.uniform(-100, 200) + zone["population"] * 0.008
        pressure = 3.5 + random.uniform(-0.8, 1.2)
        quality = 82 + random.uniform(-8, 6)
        reservoir_level = 55 + random.uniform(-10, 15)
        daily_demand = zone["population"] * 0.15 + random.uniform(-2000, 3000)
        results.append({
            "zone_id": zone["id"],
            "name": zone["name"],
            "flow_rate_lps": round(flow, 1),
            "pressure_bar": round(pressure, 2),
            "quality_index": round(quality, 1),
            "reservoir_level_pct": round(reservoir_level, 1),
            "daily_demand_m3": round(daily_demand, 0),
            "population_served": zone["population"],
            "status": "normal" if quality >= 75 else "degraded" if quality >= 60 else "critical",
        })
    return results


def _simulate_waste_metrics() -> list[dict]:
    results = []
    for facility in WASTE_FACILITIES:
        current_load = facility["capacity_tpd"] * random.uniform(0.4, 0.95)
        recycling_rate = random.uniform(25, 55)
        diversion_rate = random.uniform(30, 65)
        co2_saved = current_load * random.uniform(0.1, 0.4) if facility["type"] == "recycling" else 0
        results.append({
            "facility_id": facility["id"],
            "name": facility["name"],
            "type": facility["type"],
            "current_load_tpd": round(current_load, 1),
            "capacity_tpd": facility["capacity_tpd"],
            "utilization_pct": round(current_load / facility["capacity_tpd"] * 100, 1),
            "recycling_rate_pct": round(recycling_rate, 1),
            "diversion_rate_pct": round(diversion_rate, 1),
            "co2_saved_tons": round(co2_saved, 1),
            "status": "normal" if current_load < facility["capacity_tpd"] * 0.85 else "elevated",
        })
    return results


def _simulate_healthcare_load() -> list[dict]:
    results = []
    for hospital in HOSPITALS:
        occupied = int(hospital["beds"] * random.uniform(0.55, 0.95))
        emergency_wait = random.uniform(5, 45)
        surgeries_today = random.randint(15, 60)
        staff_available = random.uniform(0.75, 0.98)
        er_staff = max(1, int(staff_available * 12 * random.uniform(0.8, 1.2)))
        results.append({
            "hospital_id": hospital["id"],
            "name": hospital["name"],
            "region": hospital["region"],
            "total_beds": hospital["beds"],
            "occupied_beds": occupied,
            "bed_occupancy_pct": round(occupied / hospital["beds"] * 100, 1),
            "available_beds": hospital["beds"] - occupied,
            "emergency_wait_min": round(emergency_wait, 1),
            "surgeries_today": surgeries_today,
            "staff_availability_pct": round(staff_available * 100, 1),
            "er_staff_on_duty": er_staff,
            "status": "normal" if occupied < hospital["beds"] * 0.85 else "stressed" if occupied < hospital["beds"] * 0.95 else "critical",
        })
    return results


@app.get("/health")
async def health_check():
    return {"service": "infrastructure-intelligence", "status": "operational", "version": "1.0.0"}


@app.get("/api/v1/grid/status")
async def get_grid_status():
    substations = _simulate_grid_load()
    total_load = round(sum(s["load_mw"] for s in substations), 1)
    total_capacity = round(sum(s["capacity_mw"] for s in substations), 1)
    renewable_pct = round(32.5 + random.uniform(-3, 3), 1)
    battery_storage = round(450 + random.uniform(-30, 30), 1)
    peak_demand = round(total_load * random.uniform(1.12, 1.28), 1)
    co2_rate = round(0.35 + random.uniform(-0.05, 0.05), 3)
    return {
        "overall_status": "stable",
        "total_load_mw": total_load,
        "total_capacity_mw": total_capacity,
        "overall_utilization_pct": round(total_load / total_capacity * 100, 1),
        "renewable_energy_pct": renewable_pct,
        "battery_storage_mwh": battery_storage,
        "peak_demand_mw": peak_demand,
        "frequency_avg_hz": round(np.mean([s["frequency_hz"] for s in substations]), 3),
        "voltage_avg_kv": round(np.mean([s["voltage_kv"] for s in substations]), 1),
        "co2_emission_rate": co2_rate,
        "substations": substations,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/water/status")
async def get_water_status():
    zones = _simulate_water_flow()
    total_flow = round(sum(z["flow_rate_lps"] for z in zones), 1)
    avg_pressure = round(np.mean([z["pressure_bar"] for z in zones]), 2)
    avg_quality = round(np.mean([z["quality_index"] for z in zones]), 1)
    total_demand = round(sum(z["daily_demand_m3"] for z in zones), 0)
    reservoir_avg = round(np.mean([z["reservoir_level_pct"] for z in zones]), 1)
    return {
        "overall_status": "operational",
        "total_flow_rate_lps": total_flow,
        "average_pressure_bar": avg_pressure,
        "average_quality_index": avg_quality,
        "total_daily_demand_m3": total_demand,
        "average_reservoir_level_pct": reservoir_avg,
        "zones": zones,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/waste/status")
async def get_waste_status():
    facilities = _simulate_waste_metrics()
    total_load = round(sum(f["current_load_tpd"] for f in facilities), 1)
    total_capacity = round(sum(f["capacity_tpd"] for f in facilities), 1)
    avg_recycling = round(np.mean([f["recycling_rate_pct"] for f in facilities if f["type"] == "recycling"]), 1)
    total_co2_saved = round(sum(f["co2_saved_tons"] for f in facilities), 1)
    return {
        "overall_status": "operational",
        "total_waste_tpd": total_load,
        "total_capacity_tpd": total_capacity,
        "overall_utilization_pct": round(total_load / total_capacity * 100, 1),
        "average_recycling_rate_pct": avg_recycling,
        "total_co2_saved_tons": total_co2_saved,
        "facilities": facilities,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/healthcare/status")
async def get_healthcare_status():
    hospitals = _simulate_healthcare_load()
    total_beds = sum(h["total_beds"] for h in hospitals)
    total_occupied = sum(h["occupied_beds"] for h in hospitals)
    avg_wait = round(np.mean([h["emergency_wait_min"] for h in hospitals]), 1)
    total_surgeries = sum(h["surgeries_today"] for h in hospitals)
    avg_staff = round(np.mean([h["staff_availability_pct"] for h in hospitals]), 1)
    return {
        "overall_status": "operational",
        "total_beds": total_beds,
        "occupied_beds": total_occupied,
        "available_beds": total_beds - total_occupied,
        "bed_occupancy_pct": round(total_occupied / total_beds * 100, 1),
        "average_emergency_wait_min": avg_wait,
        "total_surgeries_today": total_surgeries,
        "average_staff_availability_pct": avg_staff,
        "hospitals": hospitals,
        "timestamp": str(time.time()),
    }


@app.post("/api/v1/grid/optimize")
async def optimize_grid(request: GridOptimizationRequest):
    load_shifts = []
    total_savings = 0
    for sub in GRID_SUBSTATIONS:
        shift = random.uniform(-50, 80)
        savings = abs(shift) * random.uniform(0.05, 0.15)
        load_shifts.append({
            "substation_id": sub["id"],
            "current_load_mw": round(sub["capacity_mw"] * random.uniform(0.6, 0.9), 1),
            "adjusted_load_mw": round(sub["capacity_mw"] * random.uniform(0.55, 0.85), 1),
            "shift_mw": round(shift, 1),
            "estimated_savings_mwh": round(savings, 2),
        })
        total_savings += savings
    return {
        "status": "optimized",
        "optimization_id": str(uuid.uuid4()),
        "target": request.target.value,
        "time_horizon_hours": request.time_horizon_hours,
        "substations_adjusted": len(load_shifts),
        "total_estimated_savings_mwh": round(total_savings, 2),
        "load_shifts": load_shifts,
        "timestamp": str(time.time()),
    }


@app.post("/api/v1/anomaly/detect")
async def detect_anomalies(request: AnomalyDetectionRequest):
    base_values = request.values if request.values else [random.uniform(70, 100) for _ in range(request.window_size)]
    arr = np.array(base_values)
    mean = float(np.mean(arr))
    std = float(np.std(arr))
    threshold = request.sensitivity * std
    anomalies = []
    for i, v in enumerate(base_values):
        z_score = (v - mean) / std if std > 0 else 0
        if abs(z_score) > request.sensitivity:
            anomalies.append({
                "index": i,
                "value": round(v, 3),
                "z_score": round(z_score, 3),
                "deviation_from_mean": round(v - mean, 3),
                "severity": "critical" if abs(z_score) > request.sensitivity * 1.5 else "warning",
            })
    return {
        "status": "analysis_complete",
        "sector": request.sector,
        "metric": request.metric,
        "data_points_analyzed": len(base_values),
        "anomalies_detected": len(anomalies),
        "mean": round(mean, 3),
        "std": round(std, 3),
        "threshold": round(threshold, 3),
        "anomalies": anomalies,
        "timestamp": str(time.time()),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
