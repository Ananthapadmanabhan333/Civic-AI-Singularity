"""
CIVIC-AI SINGULARITY - Transportation Intelligence Service
Traffic flow, congestion hotspots, signal optimization, public transit, and routing
"""
import asyncio
import math
import random
import time
import uuid
from enum import Enum
from typing import Optional

import numpy as np
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(
    title="Transportation Intelligence Service",
    version="1.0.0",
    description="Real-time traffic monitoring, congestion prediction, signal optimization, and routing engine",
)

ROAD_SEGMENTS = [
    {"id": "road_001", "name": "Highway 101 Northbound", "type": "highway", "length_km": 12.4, "lanes": 4, "speed_limit": 110, "region": "north"},
    {"id": "road_002", "name": "Highway 101 Southbound", "type": "highway", "length_km": 12.4, "lanes": 4, "speed_limit": 110, "region": "south"},
    {"id": "road_003", "name": "Downtown Ring Road", "type": "arterial", "length_km": 8.7, "lanes": 3, "speed_limit": 60, "region": "central"},
    {"id": "road_004", "name": "East-West Corridor", "type": "arterial", "length_km": 15.2, "lanes": 3, "speed_limit": 70, "region": "east_west"},
    {"id": "road_005", "name": "North-South Connector", "type": "arterial", "length_km": 10.8, "lanes": 2, "speed_limit": 60, "region": "north_south"},
    {"id": "road_006", "name": "Industrial Access Road", "type": "collector", "length_km": 5.3, "lanes": 2, "speed_limit": 50, "region": "industrial"},
    {"id": "road_007", "name": "Suburban Boulevard", "type": "collector", "length_km": 7.6, "lanes": 2, "speed_limit": 50, "region": "suburbs"},
    {"id": "road_008", "name": "Riverside Drive", "type": "local", "length_km": 4.2, "lanes": 2, "speed_limit": 40, "region": "riverside"},
]

INTERSECTIONS = [
    {"id": "sig_001", "name": "Main & Broadway", "region": "downtown", "type": "signalized"},
    {"id": "sig_002", "name": "Highway 101 & Main", "region": "north", "type": "signalized"},
    {"id": "sig_003", "name": "East Corridor & Industrial", "region": "east", "type": "signalized"},
    {"id": "sig_004", "name": "Ring Road & North-South", "region": "central", "type": "signalized"},
    {"id": "sig_005", "name": "Suburban & Riverside", "region": "suburbs", "type": "signalized"},
    {"id": "sig_006", "name": "West Gate & Corridor", "region": "west", "type": "signalized"},
]

TRANSIT_ROUTES = [
    {"id": "bus_001", "name": "Blue Line", "type": "bus", "stops": 24, "length_km": 18.5, "frequency_min": 10},
    {"id": "bus_002", "name": "Red Line", "type": "bus", "stops": 18, "length_km": 14.2, "frequency_min": 8},
    {"id": "bus_003", "name": "Green Line", "type": "bus", "stops": 30, "length_km": 22.8, "frequency_min": 12},
    {"id": "metro_001", "name": "Metro Line 1", "type": "metro", "stops": 16, "length_km": 20.0, "frequency_min": 4},
    {"id": "metro_002", "name": "Metro Line 2", "type": "metro", "stops": 12, "length_km": 15.5, "frequency_min": 5},
    {"id": "tram_001", "name": "Heritage Tram", "type": "tram", "stops": 20, "length_km": 8.0, "frequency_min": 15},
]


class SignalOptimizationRequest(BaseModel):
    intersection_ids: Optional[list[str]] = None
    strategy: str = "adaptive"
    time_of_day: Optional[str] = None
    priority_route: Optional[str] = None


class RouteRequest(BaseModel):
    origin_lat: float = Field(..., ge=-90, le=90)
    origin_lng: float = Field(..., ge=-180, le=180)
    dest_lat: float = Field(..., ge=-90, le=90)
    dest_lng: float = Field(..., ge=-180, le=180)
    mode: str = "driving"
    avoid_tolls: bool = False
    prioritize_speed: bool = True


def _simulate_traffic_flow() -> list[dict]:
    results = []
    for road in ROAD_SEGMENTS:
        speed_factor = random.uniform(0.3, 0.95)
        current_speed = road["speed_limit"] * speed_factor
        volume = int(road["length_km"] * random.uniform(100, 400) * (1.0 if road["type"] == "highway" else 0.6))
        density = volume / (road["length_km"] * road["lanes"])
        travel_time = road["length_km"] / current_speed * 60
        free_flow_time = road["length_km"] / road["speed_limit"] * 60
        delay = travel_time - free_flow_time
        results.append({
            "road_id": road["id"],
            "name": road["name"],
            "type": road["type"],
            "length_km": road["length_km"],
            "speed_limit": road["speed_limit"],
            "current_speed_kmh": round(current_speed, 1),
            "volume_vehicles_per_hour": volume,
            "density_vehicles_per_km": round(density, 1),
            "travel_time_min": round(travel_time, 1),
            "delay_min": round(max(0, delay), 1),
            "congestion_level": "severe" if speed_factor < 0.4 else "heavy" if speed_factor < 0.55 else "moderate" if speed_factor < 0.75 else "light" if speed_factor < 0.9 else "free_flow",
            "status": "degraded" if speed_factor < 0.6 else "normal",
        })
    return results


def _simulate_hotspots() -> list[dict]:
    hotspots_meta = [
        ("hotspot_dt", "Downtown Core", 40.7128, -74.0060, "high"),
        ("hotspot_hw", "Highway 101 Exit 12", 40.7580, -73.9855, "severe"),
        ("hotspot_ec", "East Corridor Junction", 40.7282, -73.7949, "moderate"),
        ("hotspot_ir", "Industrial Ring Road", 40.7350, -73.8800, "moderate"),
        ("hotspot_sb", "Suburban Boulevard", 40.7000, -74.0200, "low"),
    ]
    results = []
    for hid, hname, lat, lng, base_severity in hotspots_meta:
        delay = random.uniform(2, 30)
        affected = random.randint(3, 15)
        severity = base_severity
        if delay > 20:
            severity = "severe"
        elif delay > 10:
            severity = "high"
        results.append({
            "id": hid,
            "name": hname,
            "location": {"lat": lat, "lng": lng},
            "severity": severity,
            "delay_min": round(delay, 1),
            "affected_roads": affected,
            "trend": random.choice(["worsening", "stable", "improving"]),
        })
    return results


def _simulate_signals() -> list[dict]:
    results = []
    for sig in INTERSECTIONS:
        cycle_length = random.choice([60, 75, 90, 100, 120])
        green_split = random.uniform(0.35, 0.55)
        volume_per_lane = random.randint(200, 800)
        avg_wait = volume_per_lane * 0.005 * random.uniform(0.8, 1.5)
        results.append({
            "intersection_id": sig["id"],
            "name": sig["name"],
            "region": sig["region"],
            "cycle_length_s": cycle_length,
            "green_time_s": int(cycle_length * green_split),
            "red_time_s": int(cycle_length * (1 - green_split)),
            "volume_per_lane": volume_per_lane,
            "average_wait_s": round(avg_wait, 1),
            "level_of_service": "A" if avg_wait < 10 else "B" if avg_wait < 20 else "C" if avg_wait < 35 else "D" if avg_wait < 55 else "E" if avg_wait < 80 else "F",
            "optimization_active": random.random() > 0.6,
        })
    return results


def _simulate_transit() -> list[dict]:
    results = []
    for route in TRANSIT_ROUTES:
        on_time_pct = random.uniform(72, 98)
        ridership = int(route["length_km"] * random.uniform(50, 300) * (2.0 if route["type"] == "metro" else 1.0))
        avg_headway = route["frequency_min"] * random.uniform(0.9, 1.4)
        delay = random.uniform(0, 8) if on_time_pct < 85 else 0
        results.append({
            "route_id": route["id"],
            "name": route["name"],
            "type": route["type"],
            "stops": route["stops"],
            "length_km": route["length_km"],
            "scheduled_frequency_min": route["frequency_min"],
            "actual_headway_min": round(avg_headway, 1),
            "on_time_percentage": round(on_time_pct, 1),
            "ridership_today": ridership,
            "delay_min": round(delay, 1),
            "status": "on_time" if on_time_pct >= 90 else "delayed" if on_time_pct >= 75 else "disrupted",
        })
    return results


def _generate_forecast() -> list[dict]:
    hours = list(range(0, 24))
    forecasts = []
    for h in hours:
        base_speed = 80
        if 7 <= h <= 9:
            base_speed = 35 + random.uniform(-5, 10)
        elif 16 <= h <= 19:
            base_speed = 30 + random.uniform(-5, 10)
        elif 22 <= h or h <= 5:
            base_speed = 95 + random.uniform(-5, 5)
        elif 12 <= h <= 14:
            base_speed = 60 + random.uniform(-10, 10)
        else:
            base_speed = 70 + random.uniform(-10, 10)
        congestion = max(0, min(1, (110 - base_speed) / 110))
        forecasts.append({
            "hour": h,
            "predicted_avg_speed_kmh": round(base_speed, 1),
            "congestion_index": round(congestion, 3),
            "confidence": round(0.75 + random.uniform(-0.1, 0.15), 2),
            "period": "morning_rush" if 7 <= h <= 9 else "evening_rush" if 16 <= h <= 19 else "night" if h >= 22 or h <= 5 else "midday" if 12 <= h <= 14 else "off_peak",
        })
    return forecasts


@app.get("/health")
async def health_check():
    return {"service": "transportation-intelligence", "status": "operational", "version": "1.0.0"}


@app.get("/api/v1/traffic/flow")
async def get_traffic_flow():
    segments = _simulate_traffic_flow()
    avg_speed = round(np.mean([s["current_speed_kmh"] for s in segments]), 1)
    total_volume = sum(s["volume_vehicles_per_hour"] for s in segments)
    total_delay = round(sum(s["delay_min"] for s in segments), 1)
    return {
        "network_summary": {
            "average_speed_kmh": avg_speed,
            "total_volume_per_hour": total_volume,
            "total_delay_min": total_delay,
            "network_efficiency_pct": round(avg_speed / 110 * 100, 1),
        },
        "segments": segments,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/traffic/hotspots")
async def get_traffic_hotspots():
    hotspots = _simulate_hotspots()
    severe_count = sum(1 for h in hotspots if h["severity"] in ("severe", "high"))
    return {
        "total_hotspots": len(hotspots),
        "severe_hotspots": severe_count,
        "hotspots": hotspots,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/traffic/signals")
async def get_traffic_signals():
    signals = _simulate_signals()
    optimized_count = sum(1 for s in signals if s["optimization_active"])
    return {
        "total_intersections": len(signals),
        "optimized_intersections": optimized_count,
        "average_wait_s": round(np.mean([s["average_wait_s"] for s in signals]), 1),
        "signals": signals,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/transit/status")
async def get_transit_status():
    routes = _simulate_transit()
    total_ridership = sum(r["ridership_today"] for r in routes)
    on_time_count = sum(1 for r in routes if r["status"] == "on_time")
    avg_on_time = round(np.mean([r["on_time_percentage"] for r in routes]), 1)
    return {
        "total_routes": len(routes),
        "total_ridership_today": total_ridership,
        "routes_on_time": on_time_count,
        "average_on_time_pct": avg_on_time,
        "routes": routes,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/routing/optimize")
async def optimize_route(
    origin_lat: float = Query(...),
    origin_lng: float = Query(...),
    dest_lat: float = Query(...),
    dest_lng: float = Query(...),
    mode: str = "driving",
    avoid_tolls: bool = False,
):
    dist_km = round(math.sqrt((dest_lat - origin_lat)**2 + (dest_lng - origin_lng)**2) * 111, 1)
    if mode == "driving":
        base_speed = random.uniform(35, 65)
        time_min = round(dist_km / base_speed * 60, 1)
        fuel_est = round(dist_km * random.uniform(0.08, 0.14), 2)
    elif mode == "transit":
        base_speed = random.uniform(20, 35)
        time_min = round(dist_km / base_speed * 60 + random.uniform(5, 15), 1)
        fuel_est = 0
    else:
        base_speed = random.uniform(5, 12)
        time_min = round(dist_km / base_speed * 60, 1)
        fuel_est = 0
    alternative_routes = []
    for i in range(3):
        alt_dist = dist_km * random.uniform(0.9, 1.4)
        alt_time = round(alt_dist / (base_speed * random.uniform(0.8, 1.15)) * 60, 1)
        alternative_routes.append({
            "name": f"Route {chr(65 + i)}",
            "distance_km": round(alt_dist, 1),
            "estimated_time_min": alt_time,
            "traffic_condition": random.choice(["light", "moderate", "heavy"]),
        })
    alternative_routes.sort(key=lambda r: r["estimated_time_min"])
    return {
        "origin": {"lat": origin_lat, "lng": origin_lng},
        "destination": {"lat": dest_lat, "lng": dest_lng},
        "mode": mode,
        "recommended_route": alternative_routes[0],
        "alternative_routes": alternative_routes[1:],
        "distance_km": dist_km,
        "estimated_time_min": time_min,
        "fuel_estimate_l": fuel_est,
        "avoid_tolls": avoid_tolls,
        "timestamp": str(time.time()),
    }


@app.post("/api/v1/traffic/signal/optimize")
async def optimize_signals(request: SignalOptimizationRequest):
    targets = request.intersection_ids or [s["id"] for s in INTERSECTIONS]
    optimizations = []
    total_improvement = 0
    for tid in targets:
        old_wait = random.uniform(20, 60)
        new_wait = old_wait * random.uniform(0.55, 0.85)
        improvement = old_wait - new_wait
        optimizations.append({
            "intersection_id": tid,
            "previous_avg_wait_s": round(old_wait, 1),
            "optimized_avg_wait_s": round(new_wait, 1),
            "improvement_s": round(improvement, 1),
            "improvement_pct": round(improvement / old_wait * 100, 1),
            "new_cycle_time_s": random.choice([60, 75, 90]),
            "new_green_split": round(random.uniform(0.4, 0.6), 2),
        })
        total_improvement += improvement
    return {
        "status": "optimization_applied",
        "optimization_id": str(uuid.uuid4()),
        "strategy": request.strategy,
        "intersections_optimized": len(optimizations),
        "total_wait_reduction_s": round(total_improvement, 1),
        "average_improvement_pct": round(total_improvement / (len(optimizations) * 40) * 100, 1) if optimizations else 0,
        "optimizations": optimizations,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/traffic/forecast")
async def get_traffic_forecast():
    forecasts = _generate_forecast()
    peak_hours = [f for f in forecasts if f["period"] in ("morning_rush", "evening_rush")]
    avg_peak_speed = round(np.mean([f["predicted_avg_speed_kmh"] for f in peak_hours]), 1)
    return {
        "forecast_window_hours": 24,
        "data_points": len(forecasts),
        "average_peak_speed_kmh": avg_peak_speed,
        "worst_hour": min(forecasts, key=lambda f: f["predicted_avg_speed_kmh"]),
        "best_hour": max(forecasts, key=lambda f: f["predicted_avg_speed_kmh"]),
        "hourly_forecast": forecasts,
        "timestamp": str(time.time()),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
