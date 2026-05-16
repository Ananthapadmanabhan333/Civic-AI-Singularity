"""
CIVIC-AI SINGULARITY - Environmental Intelligence Service
Air quality monitoring, weather, water bodies, noise pollution, green spaces, and forecasts
"""
import asyncio
import math
import random
import time
from typing import Optional

import numpy as np
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(
    title="Environmental Intelligence Service",
    version="1.0.0",
    description="Real-time environmental monitoring and forecasting platform",
)

AIR_QUALITY_STATIONS = [
    {"id": "aq_01", "name": "Downtown Monitoring Station", "region": "downtown", "lat": 40.7128, "lng": -74.0060},
    {"id": "aq_02", "name": "Suburban Residential Station", "region": "suburbs", "lat": 40.7282, "lng": -73.7949},
    {"id": "aq_03", "name": "Industrial Zone Station", "region": "industrial", "lat": 40.7350, "lng": -73.8800},
    {"id": "aq_04", "name": "Riverside Park Station", "region": "riverside", "lat": 40.7200, "lng": -74.0100},
    {"id": "aq_05", "name": "East Side Monitoring", "region": "east", "lat": 40.7400, "lng": -73.9500},
    {"id": "aq_06", "name": "West Side Monitoring", "region": "west", "lat": 40.7500, "lng": -74.0200},
]

WATER_BODIES = [
    {"id": "river_01", "name": "Central River", "type": "river", "lat": 40.7150, "lng": -74.0050},
    {"id": "lake_01", "name": "Reservoir Lake", "type": "reservoir", "lat": 40.7300, "lng": -73.9800},
    {"id": "lake_02", "name": "Recreation Lake", "type": "lake", "lat": 40.7450, "lng": -73.9500},
    {"id": "river_02", "name": "Industrial Canal", "type": "canal", "lat": 40.7380, "lng": -73.8900},
]

NOISE_SENSORS = [
    {"id": "noise_01", "region": "downtown", "lat": 40.7128, "lng": -74.0060},
    {"id": "noise_02", "region": "residential_north", "lat": 40.7282, "lng": -73.7949},
    {"id": "noise_03", "region": "industrial", "lat": 40.7350, "lng": -73.8800},
    {"id": "noise_04", "region": "suburbs", "lat": 40.7000, "lng": -74.0200},
    {"id": "noise_05", "region": "commercial", "lat": 40.7200, "lng": -73.9900},
    {"id": "noise_06", "region": "airport_zone", "lat": 40.7500, "lng": -73.8600},
]

GREEN_SPACES = [
    {"id": "park_01", "name": "Central Park", "type": "urban_park", "area_hectares": 341, "region": "central"},
    {"id": "park_02", "name": "Riverside Gardens", "type": "garden", "area_hectares": 45, "region": "riverside"},
    {"id": "park_03", "name": "Botanical Reserve", "type": "nature_reserve", "area_hectares": 180, "region": "north"},
    {"id": "park_04", "name": "Community Park East", "type": "neighborhood_park", "area_hectares": 12, "region": "east"},
    {"id": "park_05", "name": "Sports Complex", "type": "recreation", "area_hectares": 28, "region": "west"},
    {"id": "park_06", "name": "Green Corridor", "type": "greenway", "area_hectares": 65, "region": "south"},
]


def _simulate_air_quality() -> list[dict]:
    results = []
    base_aqi_by_region = {"downtown": 75, "suburbs": 45, "industrial": 95, "riverside": 50, "east": 60, "west": 55}
    for station in AIR_QUALITY_STATIONS:
        base = base_aqi_by_region.get(station["region"], 60)
        aqi = max(0, int(base + random.uniform(-12, 12)))
        pm25 = round(aqi * random.uniform(0.25, 0.45), 1)
        pm10 = round(pm25 * random.uniform(1.5, 2.5), 1)
        no2 = round(random.uniform(10, 60), 1)
        o3 = round(random.uniform(20, 80), 1)
        so2 = round(random.uniform(2, 20), 1)
        co = round(random.uniform(0.2, 2.0), 2)
        category = "good" if aqi <= 50 else "moderate" if aqi <= 100 else "unhealthy_sensitive" if aqi <= 150 else "unhealthy"
        results.append({
            "station_id": station["id"],
            "name": station["name"],
            "region": station["region"],
            "aqi": aqi,
            "category": category,
            "pollutants": {
                "pm25": pm25,
                "pm10": pm10,
                "no2": no2,
                "o3": o3,
                "so2": so2,
                "co": co,
            },
            "dominant_pollutant": random.choice(["pm25", "o3", "no2"]),
        })
    return results


def _simulate_weather() -> dict:
    hour = time.localtime().tm_hour
    is_day = 6 <= hour <= 19
    temp = 26 + random.uniform(-5, 8)
    humidity = 55 + random.uniform(-15, 20)
    wind_speed = 10 + random.uniform(-5, 15)
    wind_dir = random.choice(["N", "NE", "E", "SE", "S", "SW", "W", "NW"])
    pressure = 1013 + random.uniform(-15, 15)
    cloud_cover = random.uniform(0, 100)
    precip_prob = max(0, min(1, (humidity - 50) / 100 * 0.8))
    uv_index = round(max(0, random.uniform(0, 8) if is_day else 0), 1)
    visibility = random.uniform(5, 20)
    return {
        "temperature_c": round(temp, 1),
        "feels_like_c": round(temp - 2 + random.uniform(-2, 4), 1),
        "humidity_pct": round(humidity, 1),
        "wind_speed_kmh": round(wind_speed, 1),
        "wind_direction": wind_dir,
        "wind_gust_kmh": round(wind_speed * random.uniform(1.2, 1.8), 1),
        "pressure_hpa": round(pressure, 1),
        "cloud_cover_pct": round(cloud_cover, 1),
        "precipitation_probability": round(precip_prob, 2),
        "uv_index": uv_index,
        "visibility_km": round(visibility, 1),
        "condition": "clear" if cloud_cover < 20 else "partly_cloudy" if cloud_cover < 60 else "cloudy" if cloud_cover < 85 else "overcast",
        "is_day": is_day,
    }


def _simulate_water_bodies() -> list[dict]:
    results = []
    for wb in WATER_BODIES:
        water_level = random.uniform(1.5, 8.0) if wb["type"] == "river" else random.uniform(20, 60)
        capacity = random.uniform(40, 90) if wb["type"] == "reservoir" else 100
        quality = 70 + random.uniform(-15, 15)
        temperature = 22 + random.uniform(-4, 6)
        turbidity = random.uniform(0.5, 8.0)
        ph = round(random.uniform(6.5, 8.5), 1)
        dissolved_o2 = round(random.uniform(5, 12), 1)
        flood_risk = "low"
        if wb["type"] == "river" and water_level > 6:
            flood_risk = "elevated"
        elif wb["type"] == "river" and water_level > 4:
            flood_risk = "moderate"
        results.append({
            "water_body_id": wb["id"],
            "name": wb["name"],
            "type": wb["type"],
            "water_level": round(water_level, 1),
            "capacity_pct": round(capacity, 1) if wb["type"] == "reservoir" else None,
            "quality_index": round(quality, 1),
            "temperature_c": round(temperature, 1),
            "turbidity_ntu": round(turbidity, 1),
            "ph": ph,
            "dissolved_oxygen_mg_l": dissolved_o2,
            "flood_risk": flood_risk,
            "status": "good" if quality >= 80 else "fair" if quality >= 60 else "poor",
        })
    return results


def _simulate_noise() -> list[dict]:
    results = []
    base_by_region = {
        "downtown": 72, "residential_north": 52, "industrial": 68,
        "suburbs": 45, "commercial": 63, "airport_zone": 78,
    }
    for sensor in NOISE_SENSORS:
        base = base_by_region.get(sensor["region"], 55)
        current = base + random.uniform(-8, 8)
        peak = current + random.uniform(5, 20)
        results.append({
            "sensor_id": sensor["id"],
            "region": sensor["region"],
            "current_db": round(current, 1),
            "peak_db": round(peak, 1),
            "min_db": round(current - random.uniform(3, 10), 1),
            "avg_last_hour_db": round(current + random.uniform(-2, 2), 1),
            "category": "quiet" if current < 45 else "moderate" if current < 55 else "loud" if current < 65 else "very_loud" if current < 75 else "dangerous",
        })
    return results


def _simulate_green_spaces() -> list[dict]:
    results = []
    for gs in GREEN_SPACES:
        visitors_today = int(gs["area_hectares"] * random.uniform(10, 80) * (2.0 if gs["type"] == "urban_park" else 1.0))
        tree_coverage = random.uniform(25, 85)
        air_quality_impact = round(tree_coverage * random.uniform(0.01, 0.03), 3)
        carbon_seq = round(gs["area_hectares"] * random.uniform(2, 8), 1)
        maintenance_status = random.choice(["excellent", "good", "fair"])
        results.append({
            "space_id": gs["id"],
            "name": gs["name"],
            "type": gs["type"],
            "area_hectares": gs["area_hectares"],
            "visitors_today": visitors_today,
            "tree_coverage_pct": round(tree_coverage, 1),
            "air_quality_improvement": air_quality_impact,
            "carbon_sequestration_tons": carbon_seq,
            "maintenance_status": maintenance_status,
        })
    return results


def _generate_forecast() -> dict:
    current_weather = _simulate_weather()
    hourly = []
    for h in range(24):
        hourly.append({
            "hour": h,
            "temperature_c": round(current_weather["temperature_c"] + random.uniform(-3, 5) + 2 * math.sin(math.pi * (h - 14) / 12), 1),
            "humidity_pct": round(min(100, current_weather["humidity_pct"] + random.uniform(-10, 10)), 1),
            "wind_speed_kmh": round(current_weather["wind_speed_kmh"] + random.uniform(-3, 5), 1),
            "precipitation_probability": round(max(0, min(1, current_weather["precipitation_probability"] + random.uniform(-0.2, 0.2))), 2),
            "condition": random.choice(["clear", "partly_cloudy", "cloudy"]),
        })
    return {
        "generated_at": str(time.time()),
        "current": current_weather,
        "hourly_forecast": hourly,
        "summary": {
            "high_temperature_c": round(max(h["temperature_c"] for h in hourly), 1),
            "low_temperature_c": round(min(h["temperature_c"] for h in hourly), 1),
            "average_humidity_pct": round(np.mean([h["humidity_pct"] for h in hourly]), 1),
            "max_wind_kmh": round(max(h["wind_speed_kmh"] for h in hourly), 1),
            "rain_chance_pct": round(max(h["precipitation_probability"] for h in hourly) * 100, 0),
        },
    }


@app.get("/health")
async def health_check():
    return {"service": "environmental-intelligence", "status": "operational", "version": "1.0.0"}


@app.get("/api/v1/air-quality")
async def get_air_quality():
    stations = _simulate_air_quality()
    avg_aqi = round(np.mean([s["aqi"] for s in stations]), 1)
    worst_station = max(stations, key=lambda s: s["aqi"])
    return {
        "overall_aqi": int(avg_aqi),
        "overall_category": "good" if avg_aqi <= 50 else "moderate" if avg_aqi <= 100 else "unhealthy_sensitive",
        "stations_monitored": len(stations),
        "worst_region": {"name": worst_station["name"], "aqi": worst_station["aqi"]},
        "stations": stations,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/weather")
async def get_weather():
    return _simulate_weather()


@app.get("/api/v1/water-bodies")
async def get_water_bodies():
    bodies = _simulate_water_bodies()
    flood_risks = [b for b in bodies if b["flood_risk"] in ("elevated", "high")]
    return {
        "total_water_bodies": len(bodies),
        "flood_risk_alerts": len(flood_risks),
        "water_bodies": bodies,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/noise")
async def get_noise_pollution():
    sensors = _simulate_noise()
    avg_noise = round(np.mean([s["current_db"] for s in sensors]), 1)
    return {
        "average_noise_db": avg_noise,
        "noise_zone": "quiet" if avg_noise < 45 else "moderate" if avg_noise < 55 else "loud" if avg_noise < 65 else "very_loud",
        "sensors": sensors,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/green-spaces")
async def get_green_spaces():
    spaces = _simulate_green_spaces()
    total_area = round(sum(s["area_hectares"] for s in spaces), 1)
    total_visitors = sum(s["visitors_today"] for s in spaces)
    total_carbon_seq = round(sum(s["carbon_sequestration_tons"] for s in spaces), 1)
    return {
        "total_green_spaces": len(spaces),
        "total_area_hectares": total_area,
        "visitors_today": total_visitors,
        "total_carbon_sequestration_tons": total_carbon_seq,
        "green_spaces": spaces,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/environment/forecast")
async def get_environmental_forecast():
    forecast = _generate_forecast()
    aqi_forecast = []
    regions = ["downtown", "suburbs", "industrial"]
    for region in regions:
        base = {"downtown": 75, "suburbs": 45, "industrial": 95}[region]
        for h in range(0, 24, 3):
            aqi_forecast.append({
                "region": region,
                "hour": h,
                "predicted_aqi": int(base + random.uniform(-10, 10)),
                "confidence": round(0.75 + random.uniform(-0.1, 0.15), 2),
            })
    return {
        "weather_forecast": forecast,
        "air_quality_forecast": aqi_forecast,
        "timestamp": str(time.time()),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
