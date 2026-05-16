import asyncio
import hashlib
import time
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from typing import Any

import numpy as np
import orjson
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import ORJSONResponse
from pydantic import BaseModel, Field, field_validator

from sensor_simulator import SensorSimulator

# ---------------------------------------------------------------------------
# App & middleware
# ---------------------------------------------------------------------------

app = FastAPI(
    title="CIVIC-AI Singularity — IoT Ingestion Service",
    version="1.0.0",
    docs_url="/api/docs",
    default_response_class=ORJSONResponse,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

simulator = SensorSimulator(num_sensors=120)

# ---------------------------------------------------------------------------
# In-memory stores (simulating Kafka / persistent storage)
# ---------------------------------------------------------------------------

_telemetry_buffer: list[dict[str, Any]] = []
_buffer_lock = asyncio.Lock()
BATCH_FLUSH_INTERVAL = 5.0
BATCH_MAX_SIZE = 500

_rate_limiter: dict[str, list[float]] = defaultdict(list)
RATE_LIMIT_WINDOW = 1.0
RATE_LIMIT_MAX = 100

# ---------------------------------------------------------------------------
# Pydantic schemas
# ---------------------------------------------------------------------------


class TelemetryPoint(BaseModel):
    sensor_id: str
    sensor_type: str
    timestamp: str | None = None
    value: float
    unit: str = ""
    latitude: float | None = None
    longitude: float | None = None
    quality: float = Field(default=1.0, ge=0.0, le=1.0)
    metadata: dict[str, Any] = Field(default_factory=dict)

    @field_validator("sensor_id")
    @classmethod
    def sensor_id_nonempty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("sensor_id must not be empty")
        return v.strip()


class TelemetryBatch(BaseModel):
    device_id: str | None = None
    api_key: str | None = None
    readings: list[TelemetryPoint]

    @field_validator("readings")
    @classmethod
    def batch_not_empty(cls, v: list[TelemetryPoint]) -> list[TelemetryPoint]:
        if not v:
            raise ValueError("readings must contain at least one point")
        return v


class TelemetryResponse(BaseModel):
    ingested: int
    batch_id: str
    status: str = "accepted"


class ProtocolMessage(BaseModel):
    protocol: str  # mqtt | http | coap | lorawan
    topic: str | None = None
    payload: dict[str, Any]
    qos: int = 0
    received_at: str | None = None


# ---------------------------------------------------------------------------
# Protocol conversion layer
# ---------------------------------------------------------------------------


def _normalize_protocol_message(msg: ProtocolMessage) -> TelemetryPoint | None:
    """Convert a protocol-agnostic message into a canonical TelemetryPoint."""
    raw = msg.payload
    try:
        return TelemetryPoint(
            sensor_id=raw.get("sensor_id") or raw.get("id", str(uuid.uuid4())),
            sensor_type=raw.get("sensor_type") or "unknown",
            timestamp=raw.get("timestamp"),
            value=float(raw.get("value", 0.0)),
            unit=raw.get("unit", ""),
            latitude=raw.get("lat") or raw.get("latitude"),
            longitude=raw.get("lon") or raw.get("longitude"),
            quality=float(raw.get("quality", 1.0)),
            metadata=raw.get("metadata", {}),
        )
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------------------
# Rate limiter
# ---------------------------------------------------------------------------


def _check_rate_limit(client_key: str = "default") -> bool:
    now = time.monotonic()
    window = _rate_limiter[client_key]
    # prune old entries
    while window and window[0] < now - RATE_LIMIT_WINDOW:
        window.pop(0)
    if len(window) >= RATE_LIMIT_MAX:
        return False
    window.append(now)
    return True


# ---------------------------------------------------------------------------
# Background batch flusher (simulates Kafka producer)
# ---------------------------------------------------------------------------


async def _flush_batch() -> None:
    """Simulate publishing a batch of telemetry to Kafka."""
    async with _buffer_lock:
        if not _telemetry_buffer:
            return
        batch = _telemetry_buffer[:]
        _telemetry_buffer.clear()

    # Simulate Kafka produce latency
    await asyncio.sleep(0.05)

    # In production: aiokafka.AIOKafkaProducer.send()
    # Here we just log the batch metadata
    sensor_count = len({r["sensor_id"] for r in batch})
    print(
        f"[Kafka] Flushed {len(batch)} records "
        f"({sensor_count} unique sensors) — "
        f"batch_id={hashlib.md5(orjson.dumps(batch)).hexdigest()[:12]}"
    )


async def _batch_flusher_loop() -> None:
    while True:
        await asyncio.sleep(BATCH_FLUSH_INTERVAL)
        await _flush_batch()


# ---------------------------------------------------------------------------
# REST endpoints
# ---------------------------------------------------------------------------


@app.on_event("startup")
async def startup() -> None:
    asyncio.create_task(_batch_flusher_loop())
    print(f"[Ingestion] Sensor simulator active: {simulator.count} sensors")
    print(f"[Ingestion] Batch flush every {BATCH_FLUSH_INTERVAL}s (max {BATCH_MAX_SIZE})")


@app.get("/health", response_class=ORJSONResponse)
async def health() -> dict[str, Any]:
    return {
        "service": "civic-iot-ingestion",
        "status": "healthy",
        "sensors_registered": simulator.count,
        "buffer_size": len(_telemetry_buffer),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.post(
    "/api/v1/telemetry/batch",
    response_model=TelemetryResponse,
    status_code=202,
)
async def ingest_telemetry(batch: TelemetryBatch, request: Request) -> TelemetryResponse:
    client = request.client.host if request.client else "unknown"
    if not _check_rate_limit(client):
        raise HTTPException(status_code=429, detail="Rate limit exceeded")

    batch_id = str(uuid.uuid4())
    validated: list[dict[str, Any]] = []
    for point in batch.readings:
        entry = point.model_dump()
        entry["ingested_at"] = datetime.now(timezone.utc).isoformat()
        entry["protocol"] = "http"
        entry["batch_id"] = batch_id
        validated.append(entry)

    async with _buffer_lock:
        _telemetry_buffer.extend(validated)
        if len(_telemetry_buffer) >= BATCH_MAX_SIZE:
            asyncio.create_task(_flush_batch())

    return TelemetryResponse(ingested=len(validated), batch_id=batch_id)


@app.post("/api/v1/telemetry/protocol", status_code=202)
async def protocol_ingest(msg: ProtocolMessage) -> TelemetryResponse:
    """Ingest telemetry from any protocol (MQTT, CoAP, LoRaWAN, …)."""
    point = _normalize_protocol_message(msg)
    if point is None:
        raise HTTPException(status_code=422, detail="Could not normalize protocol message")

    batch_id = str(uuid.uuid4())
    entry = point.model_dump()
    entry["ingested_at"] = datetime.now(timezone.utc).isoformat()
    entry["protocol"] = msg.protocol
    entry["batch_id"] = batch_id
    if msg.topic:
        entry["mqtt_topic"] = msg.topic

    async with _buffer_lock:
        _telemetry_buffer.append(entry)

    return TelemetryResponse(ingested=1, batch_id=batch_id)


@app.get("/api/v1/sensors")
async def list_sensors(
    sensor_type: str | None = None,
    cluster: str | None = None,
    page: int = 1,
    size: int = 50,
) -> dict[str, Any]:
    sensors = simulator.get_registry()

    if sensor_type:
        sensors = [s for s in sensors if s["sensor_type"] == sensor_type]
    if cluster:
        sensors = [s for s in sensors if s.get("cluster") == cluster]

    total = len(sensors)
    start = (page - 1) * size
    end = start + size

    return {
        "total": total,
        "page": page,
        "size": size,
        "sensors": sensors[start:end],
    }


@app.get("/api/v1/sensors/{sensor_id}")
async def get_sensor(sensor_id: str) -> dict[str, Any]:
    sensors = simulator.get_registry()
    for s in sensors:
        if s["sensor_id"] == sensor_id:
            return s
    raise HTTPException(status_code=404, detail=f"Sensor {sensor_id} not found")


@app.get("/api/v1/sensors/{sensor_id}/telemetry")
async def get_sensor_telemetry(sensor_id: str, count: int = 10) -> dict[str, Any]:
    """Return simulated recent telemetry for a sensor."""
    async with _buffer_lock:
        readings = [r for r in _telemetry_buffer if r["sensor_id"] == sensor_id]

    if not readings:
        # Return simulated data on the fly
        sim_data = simulator.generate_reading(sensor_id)
        readings = [sim_data]

    return {
        "sensor_id": sensor_id,
        "count": min(len(readings), count),
        "readings": readings[-count:],
    }


@app.get("/api/v1/metrics")
async def metrics() -> dict[str, Any]:
    async with _buffer_lock:
        buffer_sz = len(_telemetry_buffer)
    return {
        "buffer_size": buffer_sz,
        "registered_sensors": simulator.count,
        "sensor_types": simulator.sensor_type_counts(),
    }


# ---------------------------------------------------------------------------
# MQTT broker simulation endpoint
# ---------------------------------------------------------------------------


@app.post("/api/v1/mqtt/simulate")
async def mqtt_simulate(topic: str, payload: dict[str, Any], qos: int = 0) -> dict[str, Any]:
    """Simulate an MQTT publish.  Internally converted to canonical telemetry."""
    msg = ProtocolMessage(protocol="mqtt", topic=topic, payload=payload, qos=qos)
    result = await protocol_ingest(msg)
    return {"status": "published", "topic": topic, **result.model_dump()}


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=8100, reload=False, log_level="info")
