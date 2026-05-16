"""
Sensor data simulator for CIVIC-AI Singularity.

Generates realistic IoT telemetry for 100+ sensors across 10 types,
with configurable sampling, diurnal cycles, noise, anomalies,
geo-tags, battery degradation, and signal-strength variation.
"""

from __future__ import annotations

import math
import random
import time
import uuid
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable

import numpy as np

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

SENSOR_TYPES = [
    "temperature",
    "humidity",
    "air_quality",
    "traffic",
    "water_level",
    "energy",
    "noise",
    "vibration",
    "motion",
    "light",
]

UNITS: dict[str, str] = {
    "temperature": "°C",
    "humidity": "%",
    "air_quality": "AQI",
    "traffic": "vehicles/min",
    "water_level": "m",
    "energy": "kWh",
    "noise": "dB",
    "vibration": "mm/s",
    "motion": "count",
    "light": "lux",
}

# Geographic base (centered on a fictional smart-city grid)
BASE_LAT = 12.9716
BASE_LON = 77.5946
GRID_SIZE = 0.02  # ~2 km grid


def _default_noise(amp: float = 0.02) -> Callable[[], float]:
    return lambda: random.gauss(0, amp)


def _diurnal_offset(hour: int, peak: float, trough: float) -> float:
    """Return a sinusoidal offset peaking at 14:00 and trough at 04:00."""
    rad = (hour - 14) * math.pi / 12
    return trough + (peak - trough) * (0.5 + 0.5 * math.cos(rad))


# ---------------------------------------------------------------------------
# Sensor profile factory
# ---------------------------------------------------------------------------


@dataclass
class SensorProfile:
    sensor_id: str
    sensor_type: str
    unit: str
    latitude: float
    longitude: float
    base_value: float
    diurnal_peak: float
    diurnal_trough: float
    noise_amplitude: float
    anomaly_probability: float
    anomaly_magnitude: float
    sampling_interval: float  # seconds
    battery_capacity: float = 100.0  # amp-hours
    battery_drain_rate: float = 0.001  # per reading
    signal_strength: float = field(default_factory=lambda: random.uniform(-50, -30))
    cluster: str = "default"
    installed_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )

    def generate_value(self, hour: int, step: int) -> float:
        diurnal = _diurnal_offset(hour, self.diurnal_peak, self.diurnal_trough)
        noise = random.gauss(0, self.noise_amplitude)
        drift = 0.0001 * step  # tiny long-term drift
        value = self.base_value + diurnal + noise + drift

        # Occasional anomaly
        if random.random() < self.anomaly_probability:
            anomaly = random.choice([-1, 1]) * self.anomaly_magnitude * random.uniform(
                0.5, 1.5
            )
            value += anomaly

        return round(value, 3)

    def degrade_battery(self) -> None:
        self.battery_capacity = max(0.0, self.battery_capacity - self.battery_drain_rate)

    def fluctuate_signal(self) -> None:
        self.signal_strength += random.gauss(0, 0.5)
        self.signal_strength = max(-100, min(-20, self.signal_strength))

    def to_dict(self) -> dict[str, Any]:
        return {
            "sensor_id": self.sensor_id,
            "sensor_type": self.sensor_type,
            "unit": self.unit,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "base_value": self.base_value,
            "sampling_interval": self.sampling_interval,
            "battery": round(self.battery_capacity, 2),
            "signal_strength": round(self.signal_strength, 1),
            "cluster": self.cluster,
            "installed_at": self.installed_at,
        }


# ---------------------------------------------------------------------------
# Public profile presets
# ---------------------------------------------------------------------------

SENSOR_PRESETS: dict[str, dict[str, Any]] = {
    "temperature": {
        "base_value": 25.0,
        "diurnal_peak": 8.0,
        "diurnal_trough": -4.0,
        "noise_amplitude": 0.3,
        "anomaly_probability": 0.005,
        "anomaly_magnitude": 10.0,
        "sampling_interval": 30.0,
    },
    "humidity": {
        "base_value": 60.0,
        "diurnal_peak": 10.0,
        "diurnal_trough": -15.0,
        "noise_amplitude": 1.0,
        "anomaly_probability": 0.003,
        "anomaly_magnitude": 20.0,
        "sampling_interval": 60.0,
    },
    "air_quality": {
        "base_value": 50.0,
        "diurnal_peak": 30.0,
        "diurnal_trough": -10.0,
        "noise_amplitude": 2.0,
        "anomaly_probability": 0.01,
        "anomaly_magnitude": 80.0,
        "sampling_interval": 120.0,
    },
    "traffic": {
        "base_value": 30.0,
        "diurnal_peak": 50.0,
        "diurnal_trough": -20.0,
        "noise_amplitude": 5.0,
        "anomaly_probability": 0.02,
        "anomaly_magnitude": 40.0,
        "sampling_interval": 60.0,
    },
    "water_level": {
        "base_value": 2.5,
        "diurnal_peak": 0.5,
        "diurnal_trough": -0.3,
        "noise_amplitude": 0.05,
        "anomaly_probability": 0.008,
        "anomaly_magnitude": 1.5,
        "sampling_interval": 300.0,
    },
    "energy": {
        "base_value": 100.0,
        "diurnal_peak": 80.0,
        "diurnal_trough": -40.0,
        "noise_amplitude": 3.0,
        "anomaly_probability": 0.004,
        "anomaly_magnitude": 200.0,
        "sampling_interval": 15.0,
    },
    "noise": {
        "base_value": 55.0,
        "diurnal_peak": 15.0,
        "diurnal_trough": -10.0,
        "noise_amplitude": 2.0,
        "anomaly_probability": 0.01,
        "anomaly_magnitude": 25.0,
        "sampling_interval": 10.0,
    },
    "vibration": {
        "base_value": 0.5,
        "diurnal_peak": 0.8,
        "diurnal_trough": -0.3,
        "noise_amplitude": 0.1,
        "anomaly_probability": 0.015,
        "anomaly_magnitude": 3.0,
        "sampling_interval": 5.0,
    },
    "motion": {
        "base_value": 10.0,
        "diurnal_peak": 25.0,
        "diurnal_trough": -8.0,
        "noise_amplitude": 2.0,
        "anomaly_probability": 0.02,
        "anomaly_magnitude": 50.0,
        "sampling_interval": 1.0,
    },
    "light": {
        "base_value": 500.0,
        "diurnal_peak": 800.0,
        "diurnal_trough": -450.0,
        "noise_amplitude": 20.0,
        "anomaly_probability": 0.002,
        "anomaly_magnitude": 300.0,
        "sampling_interval": 60.0,
    },
}


# ---------------------------------------------------------------------------
# Simulator
# ---------------------------------------------------------------------------


class SensorSimulator:
    """Manages a fleet of simulated IoT sensors and generates telemetry."""

    def __init__(self, num_sensors: int = 100, seed: int = 42) -> None:
        random.seed(seed)
        np.random.seed(seed)
        self._step: int = 0
        self._profiles: list[SensorProfile] = []
        self._last_hour: int = -1
        self._build_sensors(num_sensors)

    # ---- construction -----------------------------------------------------

    def _build_sensors(self, count: int) -> None:
        types_per = max(1, count // len(SENSOR_TYPES))
        cluster_names = ["alpha", "beta", "gamma", "delta", "epsilon"]
        cluster_idx = 0

        for stype in SENSOR_TYPES:
            preset = SENSOR_PRESETS[stype]
            for i in range(types_per):
                if len(self._profiles) >= count:
                    break
                # Distribute sensors in a grid with jitter
                idx = len(self._profiles)
                row = idx // 20
                col = idx % 20
                lat = BASE_LAT + row * GRID_SIZE + random.uniform(-0.005, 0.005)
                lon = BASE_LON + col * GRID_SIZE + random.uniform(-0.005, 0.005)
                sid = f"sensor-{stype}-{i:03d}-{uuid.uuid4().hex[:6]}"

                profile = SensorProfile(
                    sensor_id=sid,
                    sensor_type=stype,
                    unit=UNITS[stype],
                    latitude=round(lat, 6),
                    longitude=round(lon, 6),
                    base_value=preset["base_value"]
                    + random.uniform(-0.1 * preset["base_value"], 0.1 * preset["base_value"]),
                    diurnal_peak=preset["diurnal_peak"],
                    diurnal_trough=preset["diurnal_trough"],
                    noise_amplitude=preset["noise_amplitude"],
                    anomaly_probability=preset["anomaly_probability"],
                    anomaly_magnitude=preset["anomaly_magnitude"],
                    sampling_interval=preset["sampling_interval"],
                    battery_drain_rate=random.uniform(0.0005, 0.002),
                    signal_strength=random.uniform(-50, -30),
                    cluster=cluster_names[cluster_idx % len(cluster_names)],
                )
                self._profiles.append(profile)
                cluster_idx += 1

    # ---- public API -------------------------------------------------------

    @property
    def count(self) -> int:
        return len(self._profiles)

    def get_registry(self) -> list[dict[str, Any]]:
        return [p.to_dict() for p in self._profiles]

    def sensor_type_counts(self) -> dict[str, int]:
        counts: dict[str, int] = defaultdict(int)
        for p in self._profiles:
            counts[p.sensor_type] += 1
        return dict(counts)

    def generate_reading(self, sensor_id: str | None = None) -> dict[str, Any]:
        """Generate a single telemetry reading, optionally for a specific sensor."""
        if sensor_id:
            profile = next((p for p in self._profiles if p.sensor_id == sensor_id), None)
            if profile is None:
                raise ValueError(f"Unknown sensor: {sensor_id}")
        else:
            profile = random.choice(self._profiles)

        now = datetime.now(timezone.utc)
        hour = now.hour

        value = profile.generate_value(hour, self._step)
        profile.degrade_battery()
        profile.fluctuate_signal()

        return {
            "sensor_id": profile.sensor_id,
            "sensor_type": profile.sensor_type,
            "unit": profile.unit,
            "value": value,
            "latitude": profile.latitude,
            "longitude": profile.longitude,
            "quality": max(0.0, min(1.0, 1.0 - (100 - profile.signal_strength) / 100)),
            "battery": round(profile.battery_capacity, 2),
            "signal_strength": round(profile.signal_strength, 1),
            "timestamp": now.isoformat(),
            "cluster": profile.cluster,
        }

    def generate_batch(
        self,
        count: int = 50,
        protocol: str = "http",
    ) -> list[dict[str, Any]]:
        """Generate a batch of readings across random sensors."""
        self._step += 1
        return [self.generate_reading() for _ in range(count)]

    def get_anomalous_readings(
        self, count: int = 5, force: bool = True
    ) -> list[dict[str, Any]]:
        """Generate readings guaranteed to contain anomalies."""
        readings: list[dict[str, Any]] = []
        for _ in range(count):
            profile = random.choice(self._profiles)
            # Force a large anomaly
            value = profile.generate_value(
                datetime.now(timezone.utc).hour, self._step
            )
            anomaly_sz = profile.anomaly_magnitude * random.uniform(1.5, 3.0)
            value += random.choice([-1, 1]) * anomaly_sz
            readings.append(
                {
                    "sensor_id": profile.sensor_id,
                    "sensor_type": profile.sensor_type,
                    "unit": profile.unit,
                    "value": round(value, 3),
                    "latitude": profile.latitude,
                    "longitude": profile.longitude,
                    "quality": 0.3,
                    "battery": round(profile.battery_capacity, 2),
                    "signal_strength": round(profile.signal_strength, 1),
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "cluster": profile.cluster,
                    "anomaly": True,
                }
            )
        return readings

    def get_protocol_payload(
        self, protocol: str = "mqtt"
    ) -> dict[str, Any]:
        """Return a reading formatted for a specific IoT protocol."""
        reading = self.generate_reading()
        if protocol == "mqtt":
            return {
                "topic": f"civic/{reading['cluster']}/{reading['sensor_type']}/{reading['sensor_id']}",
                "payload": reading,
                "qos": 1,
            }
        elif protocol == "coap":
            return {
                "uri": f"coap://edge-node.local/sensors/{reading['sensor_id']}",
                "payload": reading,
                "method": "PUT",
            }
        elif protocol == "lorawan":
            return {
                "dev_eui": reading["sensor_id"],
                "port": random.randint(1, 223),
                "payload": reading,
                "spreading_factor": random.choice([7, 8, 9, 10, 11, 12]),
            }
        else:
            return reading


# ---------------------------------------------------------------------------
# Standalone demo
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    sim = SensorSimulator(num_sensors=120)
    print(f"Simulated {sim.count} sensors\n")

    print("--- Registry sample (first 3) ---")
    for s in sim.get_registry()[:3]:
        print(s)

    print("\n--- Type distribution ---")
    for t, c in sim.sensor_type_counts().items():
        print(f"  {t}: {c}")

    print("\n--- Batch of 5 readings ---")
    for r in sim.generate_batch(5):
        print(f"  [{r['sensor_type']}] {r['sensor_id']} = {r['value']} {r['unit']}  "
              f"(battery={r['battery']}%, rssi={r['signal_strength']}dBm)")

    print("\n--- Anomalous readings ---")
    for r in sim.get_anomalous_readings(3):
        print(f"  **ANOMALY** [{r['sensor_type']}] {r['sensor_id']} = {r['value']} {r['unit']}")
