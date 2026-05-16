import time
import uuid
import numpy as np
from typing import List, Optional
from datetime import datetime, timezone

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from .forecaster import EnsembleForecaster, TrendDecomposer
from .risk_analyzer import RiskAnalyzer

app = FastAPI(
    title="CIVIC-AI Cognition Service",
    description="Ensemble cognition pipeline for infrastructure intelligence",
    version="1.0.0",
)

forecaster = EnsembleForecaster()
risk_analyzer = RiskAnalyzer()
decomposer = TrendDecomposer()

start_time = time.time()

COGNITION_MODELS = {
    "ensemble-forecaster": {
        "version": "1.0.0",
        "type": "time-series",
        "ensemble_methods": ["exponential_smoothing", "holt_winters", "arima_simulation"],
        "features": ["trend_decomposition", "anomaly_detection", "confidence_intervals"],
    },
    "risk-analyzer": {
        "version": "1.0.0",
        "type": "probabilistic",
        "methods": ["monte_carlo", "multi_factor_aggregation", "impact_analysis"],
        "features": ["mitigation_generation", "dominant_factor_analysis"],
    },
    "trend-decomposer": {
        "version": "1.0.0",
        "type": "decomposition",
        "methods": ["moving_average_trend", "seasonal_decomposition"],
        "features": ["seasonal_strength_analysis"],
    },
}


class PredictRequest(BaseModel):
    features: List[float] = Field(..., description="Input feature vector")
    model_type: str = Field(default="ensemble-forecaster", description="Model type to use")
    context: Optional[dict] = None


class PredictResponse(BaseModel):
    prediction_id: str
    model_type: str
    predictions: List[float]
    confidence: float
    processing_time_ms: float
    model_version: str
    metadata: dict


class AnomalyRequest(BaseModel):
    metrics: List[float] = Field(..., description="Time-series metrics for anomaly detection")
    threshold: float = Field(default=2.0, ge=0.0, description="Anomaly threshold in std devs")


class AnomalyResponse(BaseModel):
    anomaly_id: str
    anomaly_scores: List[float]
    anomaly_indices: List[int]
    threshold: float
    anomaly_count: int
    statistics: dict


class ForecastRequest(BaseModel):
    historical_data: List[float] = Field(..., description="Historical time-series data")
    forecast_steps: int = Field(default=24, ge=1, le=365, description="Number of steps to forecast")


class ForecastResponse(BaseModel):
    forecast_id: str
    forecast: List[float]
    confidence_upper: List[float]
    confidence_lower: List[float]
    trend: List[float]
    seasonal: List[float]
    residual: List[float]
    anomaly_scores: List[float]
    mape: float
    metadata: dict


class ModelsResponse(BaseModel):
    models: dict
    total_count: int


class StatusResponse(BaseModel):
    service: str
    version: str
    status: str
    uptime_seconds: float
    active_models: int
    memory_estimates: dict


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": "cognition",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.post("/api/v1/cognition/predict", response_model=PredictResponse)
async def predict(request: PredictRequest):
    if not request.features:
        raise HTTPException(status_code=400, detail="Features cannot be empty")

    model = COGNITION_MODELS.get(request.model_type)
    if not model:
        raise HTTPException(status_code=404, detail=f"Model '{request.model_type}' not found")

    start = time.time()
    pred_id = str(uuid.uuid4())

    arr = np.array(request.features, dtype=np.float64)
    arr = np.nan_to_num(arr)

    if request.model_type == "ensemble-forecaster":
        result = forecaster.forecast(arr.tolist(), steps=min(10, len(arr)))
        predictions = result.forecast[:len(arr)]
        confidence = max(0.0, 100.0 - result.mape)
    elif request.model_type == "risk-analyzer":
        factors = [{"name": f"feature_{i}", "value": float(v), "weight": 1.0} for i, v in enumerate(arr)]
        assessment = risk_analyzer.analyze(factors)
        predictions = [assessment.overall_score, assessment.probability, assessment.impact]
        confidence = (1.0 - abs(assessment.overall_score - 0.5) * 2) * 100
    elif request.model_type == "trend-decomposer":
        t, s, r = decomposer.decompose(arr)
        predictions = t.tolist()
        strength = decomposer.compute_seasonal_strength(s, r)
        confidence = strength * 100
    else:
        predictions = arr.tolist()
        confidence = 50.0

    elapsed = (time.time() - start) * 1000

    return PredictResponse(
        prediction_id=pred_id,
        model_type=request.model_type,
        predictions=predictions,
        confidence=round(confidence, 2),
        processing_time_ms=round(elapsed, 2),
        model_version=model["version"],
        metadata={
            "input_length": len(request.features),
            "context": request.context,
        },
    )


@app.post("/api/v1/cognition/anomaly", response_model=AnomalyResponse)
async def detect_anomalies(request: AnomalyRequest):
    if not request.metrics:
        raise HTTPException(status_code=400, detail="Metrics cannot be empty")

    arr = np.array(request.metrics, dtype=np.float64)
    arr = np.nan_to_num(arr)

    mean = np.mean(arr)
    std = np.std(arr) if np.std(arr) > 0 else 1.0
    z_scores = np.abs((arr - mean) / std)

    scores = np.clip(z_scores / 10.0, 0.0, 1.0).tolist()
    anomaly_indices = [int(i) for i, z in enumerate(z_scores) if z > request.threshold]

    return AnomalyResponse(
        anomaly_id=str(uuid.uuid4()),
        anomaly_scores=scores,
        anomaly_indices=anomaly_indices,
        threshold=request.threshold,
        anomaly_count=len(anomaly_indices),
        statistics={
            "mean": round(float(mean), 4),
            "std": round(float(std), 4),
            "min": round(float(np.min(arr)), 4),
            "max": round(float(np.max(arr)), 4),
            "q25": round(float(np.percentile(arr, 25)), 4),
            "q75": round(float(np.percentile(arr, 75)), 4),
        },
    )


@app.post("/api/v1/cognition/forecast", response_model=ForecastResponse)
async def forecast(request: ForecastRequest):
    if not request.historical_data:
        raise HTTPException(status_code=400, detail="Historical data cannot be empty")
    if len(request.historical_data) < 4:
        raise HTTPException(status_code=400, detail="Need at least 4 data points")

    result = forecaster.forecast(request.historical_data, steps=request.forecast_steps)

    return ForecastResponse(
        forecast_id=str(uuid.uuid4()),
        forecast=result.forecast,
        confidence_upper=result.confidence_upper,
        confidence_lower=result.confidence_lower,
        trend=result.trend,
        seasonal=result.seasonal,
        residual=result.residual,
        anomaly_scores=result.anomaly_scores,
        mape=round(result.mape, 4),
        metadata={
            "input_length": len(request.historical_data),
            "forecast_steps": request.forecast_steps,
            "ensemble_methods": ["exponential_smoothing", "holt_winters", "arima_simulation"],
        },
    )


@app.get("/api/v1/cognition/models", response_model=ModelsResponse)
async def list_models():
    return ModelsResponse(
        models=COGNITION_MODELS,
        total_count=len(COGNITION_MODELS),
    )


@app.get("/api/v1/cognition/status", response_model=StatusResponse)
async def cognition_status():
    uptime = time.time() - start_time
    return StatusResponse(
        service="civic-ai-cognition",
        version="1.0.0",
        status="operational",
        uptime_seconds=round(uptime, 2),
        active_models=len(COGNITION_MODELS),
        memory_estimates={
            "ensemble_forecaster": "~2MB",
            "risk_analyzer": "~1MB",
            "trend_decomposer": "~0.5MB",
        },
    )
