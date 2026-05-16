from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import time
import uuid
import random
import numpy as np

app = FastAPI(title="Edge AI Orchestration", version="1.0.0")

EDGE_NODES = [
    {"id": "edge_001", "name": "Edge-Downtown-01", "status": "active", "cpu": 0.62, "memory": 0.55,
     "storage": 0.48, "temperature": 52.3, "uptime": 342000, "models": ["anomaly_detection", "traffic_prediction"]},
    {"id": "edge_002", "name": "Edge-Suburb-01", "status": "active", "cpu": 0.38, "memory": 0.42,
     "storage": 0.31, "temperature": 45.1, "uptime": 521000, "models": ["anomaly_detection"]},
    {"id": "edge_003", "name": "Edge-Industrial-01", "status": "overloaded", "cpu": 0.91, "memory": 0.87,
     "storage": 0.72, "temperature": 68.7, "uptime": 189000, "models": ["anomaly_detection", "predictive_maintenance"]},
    {"id": "edge_004", "name": "Edge-Harbor-01", "status": "active", "cpu": 0.28, "memory": 0.35,
     "storage": 0.22, "temperature": 41.5, "uptime": 654000, "models": ["environment_monitoring"]},
    {"id": "edge_005", "name": "Edge-Airport-01", "status": "idle", "cpu": 0.15, "memory": 0.22,
     "storage": 0.18, "temperature": 38.2, "uptime": 789000, "models": ["traffic_prediction", "crowd_analysis"]},
]

MODEL_REGISTRY = {
    "anomaly_detection": {"version": "2.1.0", "framework": "onnx", "size_mb": 24, "latency_ms": 8.5, "accuracy": 0.94},
    "traffic_prediction": {"version": "1.8.0", "framework": "onnx", "size_mb": 42, "latency_ms": 15.2, "accuracy": 0.89},
    "predictive_maintenance": {"version": "1.3.0", "framework": "onnx", "size_mb": 56, "latency_ms": 22.1, "accuracy": 0.91},
    "environment_monitoring": {"version": "2.0.0", "framework": "onnx", "size_mb": 18, "latency_ms": 6.3, "accuracy": 0.96},
    "crowd_analysis": {"version": "1.5.0", "framework": "onnx", "size_mb": 68, "latency_ms": 28.7, "accuracy": 0.85},
}

class InferenceRequest(BaseModel):
    node_id: str
    model: str
    input_data: dict
    priority: int = 1
    timeout_ms: int = 100

class InferenceResponse(BaseModel):
    inference_id: str
    node_id: str
    model: str
    output: dict
    confidence: float
    latency_ms: float
    timestamp: str

@app.get("/health")
async def health():
    active_nodes = sum(1 for n in EDGE_NODES if n["status"] == "active")
    return {
        "status": "operational",
        "edge_nodes_online": active_nodes,
        "models_deployed": sum(len(n["models"]) for n in EDGE_NODES),
        "uptime": time.time(),
    }

@app.get("/api/v1/edge/nodes")
async def get_edge_nodes():
    return {"nodes": EDGE_NODES, "total": len(EDGE_NODES)}

@app.get("/api/v1/edge/models")
async def get_edge_models():
    return {"models": MODEL_REGISTRY}

@app.post("/api/v1/edge/infer")
async def edge_inference(req: InferenceRequest):
    node = next((n for n in EDGE_NODES if n["id"] == req.node_id), None)
    if not node:
        raise HTTPException(404, "Edge node not found")

    model = MODEL_REGISTRY.get(req.model)
    if not model:
        raise HTTPException(404, "Model not found")

    if req.model not in node["models"]:
        raise HTTPException(400, f"Model {req.model} not deployed on node {req.node_id}")

    sim_latency = random.uniform(model["latency_ms"] * 0.8, model["latency_ms"] * 1.2)
    confidence = random.uniform(model["accuracy"] - 0.05, model["accuracy"] + 0.03)

    output = {
        "prediction": random.choice(["normal", "anomaly", "warning"]),
        "score": round(random.uniform(0, 1), 4),
        "features_analyzed": random.randint(8, 32),
        "threshold": 0.85,
    }

    return InferenceResponse(
        inference_id=str(uuid.uuid4()),
        node_id=req.node_id,
        model=req.model,
        output=output,
        confidence=round(min(confidence, 0.99), 4),
        latency_ms=round(sim_latency, 2),
        timestamp=str(time.time()),
    )

@app.get("/api/v1/edge/telemetry")
async def get_edge_telemetry():
    return {
        "aggregate": {
            "total_cpu": round(sum(n["cpu"] for n in EDGE_NODES) / len(EDGE_NODES), 2),
            "total_memory": round(sum(n["memory"] for n in EDGE_NODES) / len(EDGE_NODES), 2),
            "avg_temperature": round(sum(n["temperature"] for n in EDGE_NODES) / len(EDGE_NODES), 1),
            "total_uptime": sum(n["uptime"] for n in EDGE_NODES),
        },
        "inference_stats": {
            "total_inferences": 145892,
            "avg_latency_ms": 14.2,
            "p99_latency_ms": 42.1,
            "throughput_per_sec": 245,
        },
        "nodes": EDGE_NODES,
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8020)
