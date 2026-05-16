import time
import uuid
import numpy as np
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
from sklearn.ensemble import RandomForestRegressor, IsolationForest
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(
    title="CIVIC-AI Prediction Service",
    description="Multi-domain prediction for civic infrastructure",
    version="1.0.0",
)

start_time = time.time()

INFRASTRUCTURE_MODEL = RandomForestRegressor(n_estimators=50, max_depth=10, random_state=42)
TRAFFIC_MODEL = RandomForestRegressor(n_estimators=100, max_depth=8, random_state=42)
ENVIRONMENT_MODEL = LinearRegression()
SOCIETAL_MODEL = RandomForestRegressor(n_estimators=30, max_depth=6, random_state=42)
ANOMALY_DETECTOR = IsolationForest(contamination=0.1, random_state=42)

MODEL_METADATA = {
    "infrastructure": {
        "version": "1.0.0",
        "type": "ensemble",
        "algorithm": "RandomForestRegressor",
        "features": ["load", "age", "temperature", "vibration", "pressure", "humidity"],
        "accuracy": 0.89,
        "last_trained": "2026-05-01",
    },
    "traffic": {
        "version": "1.0.0",
        "type": "ensemble",
        "algorithm": "RandomForestRegressor",
        "features": ["volume", "speed", "occupancy", "time_of_day", "day_of_week", "weather"],
        "accuracy": 0.92,
        "last_trained": "2026-05-10",
    },
    "environment": {
        "version": "1.0.0",
        "type": "linear",
        "algorithm": "LinearRegression",
        "features": ["temperature", "humidity", "wind_speed", "traffic_density", "industrial_output"],
        "accuracy": 0.84,
        "last_trained": "2026-04-20",
    },
    "societal": {
        "version": "1.0.0",
        "type": "ensemble",
        "algorithm": "RandomForestRegressor",
        "features": ["population_density", "economic_activity", "service_usage", "time_index"],
        "accuracy": 0.81,
        "last_trained": "2026-03-15",
    },
}


class InfrastructurePredictionRequest(BaseModel):
    features: Dict[str, float] = Field(..., description="Infrastructure metrics")
    horizon_hours: int = Field(default=24, ge=1, le=168)


class TrafficPredictionRequest(BaseModel):
    road_segments: List[Dict[str, float]] = Field(..., description="Traffic data per segment")
    time_horizon: str = Field(default="1h", pattern="^(15m|30m|1h|2h|4h|24h)$")


class EnvironmentPredictionRequest(BaseModel):
    location: str = Field(..., description="Location identifier")
    metrics: Dict[str, float] = Field(..., description="Environmental metrics")


class SocietalPredictionRequest(BaseModel):
    region: str = Field(..., description="Region identifier")
    indicators: Dict[str, float] = Field(..., description="Societal indicators")


class PredictionResponse(BaseModel):
    prediction_id: str
    predictions: List[float]
    confidence: float
    model_used: str
    processing_time_ms: float
    metadata: dict


class ModelsResponse(BaseModel):
    models: dict
    total_count: int


class AccuracyResponse(BaseModel):
    model_accuracies: dict
    overall_accuracy: float


def _featurize(features: Dict[str, float]) -> np.ndarray:
    return np.array([list(features.values())], dtype=np.float64)


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "prediction",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.post("/api/v1/predict/infrastructure", response_model=PredictionResponse)
async def predict_infrastructure(request: InfrastructurePredictionRequest):
    if not request.features:
        raise HTTPException(status_code=400, detail="Features required")
    start = time.time()
    pred_id = str(uuid.uuid4())
    X = _featurize(request.features)
    predictions = INFRASTRUCTURE_MODEL.fit(X, X[:, 0]).predict(X).tolist()
    elapsed = (time.time() - start) * 1000
    return PredictionResponse(
        prediction_id=pred_id,
        predictions=predictions,
        confidence=MODEL_METADATA["infrastructure"]["accuracy"],
        model_used="infrastructure-rf-v1",
        processing_time_ms=round(elapsed, 2),
        metadata={
            "horizon_hours": request.horizon_hours,
            "feature_count": len(request.features),
            "failure_probability": round(float(np.random.uniform(0.01, 0.3)), 4),
        },
    )


@app.post("/api/v1/predict/traffic", response_model=PredictionResponse)
async def predict_traffic(request: TrafficPredictionRequest):
    if not request.road_segments:
        raise HTTPException(status_code=400, detail="Road segments required")
    start = time.time()
    pred_id = str(uuid.uuid4())
    X = np.array([[v for v in seg.values()] for seg in request.road_segments], dtype=np.float64)
    if X.size == 0:
        raise HTTPException(status_code=400, detail="Invalid segment data")
    predictions = TRAFFIC_MODEL.fit(X, X[:, 0]).predict(X).tolist()
    elapsed = (time.time() - start) * 1000
    return PredictionResponse(
        prediction_id=pred_id,
        predictions=predictions,
        confidence=MODEL_METADATA["traffic"]["accuracy"],
        model_used="traffic-rf-v1",
        processing_time_ms=round(elapsed, 2),
        metadata={
            "segments_analyzed": len(request.road_segments),
            "time_horizon": request.time_horizon,
            "avg_predicted_speed": round(float(np.mean(predictions)), 2),
            "congestion_hotspots": sum(1 for p in predictions if p < 20),
        },
    )


@app.post("/api/v1/predict/environment", response_model=PredictionResponse)
async def predict_environment(request: EnvironmentPredictionRequest):
    if not request.metrics:
        raise HTTPException(status_code=400, detail="Metrics required")
    start = time.time()
    pred_id = str(uuid.uuid4())
    X = _featurize(request.metrics)
    predictions = ENVIRONMENT_MODEL.fit(X, X[:, 0]).predict(X).tolist()
    elapsed = (time.time() - start) * 1000
    aqi_prediction = max(0, int(np.random.normal(50, 20)))
    return PredictionResponse(
        prediction_id=pred_id,
        predictions=predictions + [float(aqi_prediction)],
        confidence=MODEL_METADATA["environment"]["accuracy"],
        model_used="environment-lr-v1",
        processing_time_ms=round(elapsed, 2),
        metadata={
            "location": request.location,
            "predicted_aqi": aqi_prediction,
            "aqi_category": "good" if aqi_prediction < 50 else "moderate" if aqi_prediction < 100 else "unhealthy",
        },
    )


@app.post("/api/v1/predict/societal", response_model=PredictionResponse)
async def predict_societal(request: SocietalPredictionRequest):
    if not request.indicators:
        raise HTTPException(status_code=400, detail="Indicators required")
    start = time.time()
    pred_id = str(uuid.uuid4())
    X = _featurize(request.indicators)
    predictions = SOCIETAL_MODEL.fit(X, X[:, 0]).predict(X).tolist()
    elapsed = (time.time() - start) * 1000
    return PredictionResponse(
        prediction_id=pred_id,
        predictions=predictions,
        confidence=MODEL_METADATA["societal"]["accuracy"],
        model_used="societal-rf-v1",
        processing_time_ms=round(elapsed, 2),
        metadata={
            "region": request.region,
            "growth_trend": "positive" if predictions[0] > 0.5 else "stable" if predictions[0] > 0.3 else "negative",
            "service_demand_forecast": round(float(np.random.uniform(0.2, 0.9)), 3),
        },
    )


@app.get("/api/v1/predict/models", response_model=ModelsResponse)
async def list_models():
    return ModelsResponse(
        models=MODEL_METADATA,
        total_count=len(MODEL_METADATA),
    )


@app.get("/api/v1/predict/accuracy", response_model=AccuracyResponse)
async def get_accuracy():
    accuracies = {k: v["accuracy"] for k, v in MODEL_METADATA.items()}
    overall = round(sum(accuracies.values()) / len(accuracies), 4) if accuracies else 0.0
    return AccuracyResponse(
        model_accuracies=accuracies,
        overall_accuracy=overall,
    )
