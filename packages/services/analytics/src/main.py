"""
CIVIC-AI SINGULARITY - Analytics Service
Societal health scoring, AI predictions, trend analysis, risk assessment, and KPI tracking
"""
import asyncio
import math
import random
import time
import uuid
from typing import Optional

import numpy as np
from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(
    title="Analytics Intelligence Service",
    version="1.0.0",
    description="Advanced analytics engine for societal health metrics, predictive modeling, and risk assessment",
)


def _generate_historical_trend(days: int = 180, volatility: float = 0.05, base: float = 80.0) -> list[dict]:
    values = []
    current = base
    for d in range(days):
        current += random.uniform(-volatility * base, volatility * base)
        current = max(0, min(100, current))
        values.append({
            "date": f"2024-{(d // 30) + 1:02d}-{(d % 30) + 1:02d}",
            "score": round(current, 1),
            "day_offset": d,
        })
    return values


def _generate_predictions() -> dict:
    sectors = ["transportation", "energy", "water", "healthcare", "environment", "emergency"]
    predictions = []
    risk_assessments = []
    for sector in sectors:
        predictions.append({
            "sector": sector,
            "metric": f"{sector}_health_index",
            "current_value": round(random.uniform(65, 95), 1),
            "predicted_7d": round(random.uniform(60, 95), 1),
            "predicted_30d": round(random.uniform(55, 95), 1),
            "trend": random.choice(["improving", "stable", "declining"]),
            "confidence_7d": round(random.uniform(0.75, 0.95), 2),
            "confidence_30d": round(random.uniform(0.55, 0.85), 2),
            "volatility": round(random.uniform(0.02, 0.15), 3),
        })
        components = ["grid", "pipeline", "bridge", "tunnel", "substation", "treatment_plant"]
        for comp in random.sample(components, random.randint(1, 3)):
            risk_assessments.append({
                "sector": sector,
                "component": f"{comp}_{random.randint(1, 20):02d}",
                "risk_type": random.choice(["structural", "operational", "cyber", "environmental", "capacity"]),
                "probability": round(random.uniform(0.05, 0.45), 3),
                "impact": random.choice(["low", "moderate", "high", "critical"]),
                "risk_score": round(random.uniform(0.02, 0.8), 3),
                "estimated_timeframe": random.choice(["24h", "7d", "30d", "90d", "365d"]),
                "mitigation_status": random.choice(["none", "planned", "in_progress", "completed"]),
            })
    risk_assessments.sort(key=lambda r: r["risk_score"], reverse=True)
    return {
        "sector_predictions": predictions,
        "risk_assessments": risk_assessments[:30],
    }


def _generate_kpi() -> dict:
    categories = {
        "infrastructure": [
            {"kpi": "grid_reliability", "value": 99.97, "unit": "%", "target": 99.99, "status": "on_track"},
            {"kpi": "water_quality_compliance", "value": 98.2, "unit": "%", "target": 99.0, "status": "on_track"},
            {"kpi": "road_condition_index", "value": 82.5, "unit": "%", "target": 85.0, "status": "needs_attention"},
            {"kpi": "bridge_safety_score", "value": 88.3, "unit": "%", "target": 90.0, "status": "on_track"},
            {"kpi": "waste_diversion_rate", "value": 42.1, "unit": "%", "target": 50.0, "status": "needs_attention"},
        ],
        "safety": [
            {"kpi": "emergency_response_time", "value": 4.2, "unit": "min", "target": 5.0, "status": "exceeding"},
            {"kpi": "traffic_fatality_rate", "value": 1.8, "unit": "per_100k", "target": 2.0, "status": "on_track"},
            {"kpi": "crime_rate_index", "value": 24.5, "unit": "per_1k", "target": 30.0, "status": "exceeding"},
            {"kpi": "fire_incident_response", "value": 3.8, "unit": "min", "target": 4.5, "status": "exceeding"},
        ],
        "environment": [
            {"kpi": "average_aqi", "value": 62, "unit": "aqi", "target": 50, "status": "needs_attention"},
            {"kpi": "carbon_emissions_reduction", "value": 12.5, "unit": "%", "target": 15.0, "status": "on_track"},
            {"kpi": "renewable_energy_share", "value": 32.5, "unit": "%", "target": 40.0, "status": "needs_attention"},
            {"kpi": "green_space_per_capita", "value": 8.2, "unit": "sqm", "target": 9.0, "status": "on_track"},
        ],
        "social": [
            {"kpi": "public_transit_satisfaction", "value": 78.5, "unit": "%", "target": 80.0, "status": "on_track"},
            {"kpi": "healthcare_access_index", "value": 88.3, "unit": "%", "target": 90.0, "status": "on_track"},
            {"kpi": "digital_service_adoption", "value": 72.1, "unit": "%", "target": 75.0, "status": "on_track"},
            {"kpi": "citizen_satisfaction", "value": 81.7, "unit": "%", "target": 85.0, "status": "needs_attention"},
        ],
    }
    return categories


@app.get("/health")
async def health_check():
    return {"service": "analytics-intelligence", "status": "operational", "version": "1.0.0"}


@app.get("/api/v1/societal-health")
async def get_societal_health():
    categories = {
        "infrastructure": round(84.2 + random.uniform(-1.5, 1.5), 1),
        "environment": round(73.1 + random.uniform(-2, 2), 1),
        "safety": round(88.5 + random.uniform(-1, 1), 1),
        "mobility": round(76.3 + random.uniform(-2, 2), 1),
        "utilities": round(86.8 + random.uniform(-1.5, 1.5), 1),
        "digital": round(91.2 + random.uniform(-1, 1), 1),
        "healthcare": round(82.6 + random.uniform(-2, 2), 1),
        "education": round(85.0 + random.uniform(-1, 1), 1),
        "governance": round(87.3 + random.uniform(-1, 1), 1),
    }
    overall = round(np.mean(list(categories.values())), 1)
    trend = _generate_historical_trend(180, 0.03, 78.0)
    return {
        "overall_health": overall,
        "category_scores": categories,
        "trend_direction": "improving" if trend[-1]["score"] > trend[0]["score"] else "declining",
        "historical_trend": trend,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/predictions")
async def get_predictions():
    pred_data = _generate_predictions()
    return {
        "generated_at": str(time.time()),
        "prediction_window_days": 30,
        "model_version": "singularity-predictor-v2.3.1",
        **pred_data,
    }


@app.get("/api/v1/trends")
async def get_trends():
    sectors = ["transportation", "energy", "water", "healthcare", "environment", "emergency",
               "governance", "education", "waste_management"]
    trends = []
    for sector in sectors:
        base = random.uniform(65, 90)
        trend_data = _generate_historical_trend(90, 0.04, base)
        short_avg = np.mean([t["score"] for t in trend_data[-7:]]) if len(trend_data) >= 7 else 0
        long_avg = np.mean([t["score"] for t in trend_data])
        trends.append({
            "sector": sector,
            "current_score": trend_data[-1]["score"],
            "7d_average": round(short_avg, 1),
            "30d_average": round(long_avg, 1),
            "change_7d": round(trend_data[-1]["score"] - trend_data[-7]["score"] if len(trend_data) >= 7 else 0, 1),
            "change_30d": round(trend_data[-1]["score"] - trend_data[0]["score"], 1),
            "trend": "improving" if trend_data[-1]["score"] > trend_data[-7]["score"] else "declining",
            "volatility": round(np.std([t["score"] for t in trend_data]), 2),
            "recent_data": trend_data[-30:],
        })
    return {
        "total_sectors": len(trends),
        "improving_sectors": sum(1 for t in trends if t["trend"] == "improving"),
        "declining_sectors": sum(1 for t in trends if t["trend"] == "declining"),
        "trends": trends,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/risk-matrix")
async def get_risk_matrix():
    risk_categories = [
        {"id": "risk_infra", "category": "Infrastructure Failure", "probability": 0.08, "impact": "critical",
         "risk_score": 0.72, "mitigation": "advanced_monitoring", "responsible_teams": ["infrastructure", "emergency"]},
        {"id": "risk_cyber", "category": "Cyber Attack", "probability": 0.15, "impact": "critical",
         "risk_score": 0.68, "mitigation": "active_defense", "responsible_teams": ["security", "it"]},
        {"id": "risk_climate", "category": "Extreme Weather Event", "probability": 0.12, "impact": "high",
         "risk_score": 0.55, "mitigation": "early_warning", "responsible_teams": ["environment", "emergency"]},
        {"id": "risk_health", "category": "Health Pandemic", "probability": 0.05, "impact": "critical",
         "risk_score": 0.62, "mitigation": "surveillance", "responsible_teams": ["healthcare", "emergency"]},
        {"id": "risk_supply", "category": "Supply Chain Disruption", "probability": 0.18, "impact": "high",
         "risk_score": 0.48, "mitigation": "diversification", "responsible_teams": ["logistics", "governance"]},
        {"id": "risk_water", "category": "Water Shortage", "probability": 0.10, "impact": "high",
         "risk_score": 0.45, "mitigation": "conservation", "responsible_teams": ["water", "governance"]},
        {"id": "risk_energy", "category": "Energy Grid Overload", "probability": 0.20, "impact": "moderate",
         "risk_score": 0.38, "mitigation": "load_balancing", "responsible_teams": ["energy", "infrastructure"]},
        {"id": "risk_transport", "category": "Transport Gridlock", "probability": 0.25, "impact": "moderate",
         "risk_score": 0.35, "mitigation": "adaptive_signals", "responsible_teams": ["transportation"]},
    ]
    overall_risk = round(np.mean([r["risk_score"] for r in risk_categories]), 2)
    return {
        "overall_risk_score": overall_risk,
        "risk_level": "low" if overall_risk < 0.3 else "moderate" if overall_risk < 0.6 else "high",
        "critical_risks": sum(1 for r in risk_categories if r["impact"] == "critical"),
        "high_risks": sum(1 for r in risk_categories if r["impact"] == "high"),
        "risk_categories": risk_categories,
        "timestamp": str(time.time()),
    }


@app.get("/api/v1/kpi")
async def get_kpi():
    kpi_data = _generate_kpi()
    all_kpis = []
    for category, kpis in kpi_data.items():
        for kpi in kpis:
            all_kpis.append({**kpi, "category": category})
    total = len(all_kpis)
    on_track = sum(1 for k in all_kpis if k["status"] == "on_track")
    exceeding = sum(1 for k in all_kpis if k["status"] == "exceeding")
    needs_attention = sum(1 for k in all_kpis if k["status"] == "needs_attention")
    return {
        "total_kpis": total,
        "on_track_count": on_track,
        "exceeding_count": exceeding,
        "needs_attention_count": needs_attention,
        "health_score_pct": round((on_track + exceeding) / total * 100, 1) if total > 0 else 0,
        "categories": kpi_data,
        "timestamp": str(time.time()),
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8005)
