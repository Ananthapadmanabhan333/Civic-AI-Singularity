import random
import math
import time
from typing import Generator, List, Tuple
from .models import (
    SensorDevice, SensorTelemetry, EdgeNode, GeoPosition,
    SensorType, SensorProtocol, EdgeComputeProfile
)


class SensorSimulationEngine:
    SENSOR_TYPES = [
        (SensorType.TEMPERATURE, "°C", 15, 45, 0.5, 60),
        (SensorType.HUMIDITY, "%", 20, 95, 2, 120),
        (SensorType.PRESSURE, "hPa", 980, 1040, 1, 300),
        (SensorType.AIR_QUALITY, "AQI", 0, 200, 5, 180),
        (SensorType.NOISE, "dB", 30, 120, 1, 60),
        (SensorType.VIBRATION, "mm/s", 0, 50, 0.1, 600),
        (SensorType.TRAFFIC, "veh/h", 0, 3000, 10, 60),
        (SensorType.WATER_LEVEL, "m", 0, 15, 0.01, 300),
        (SensorType.ENERGY, "kW", 0, 1000, 5, 60),
    ]

    def __init__(self):
        self.sensors: List[SensorDevice] = []
        self._base_values: dict = {}
        self._time = time.time()

    def generate_sensor_network(self, num_sensors: int = 100, num_clusters: int = 5) -> List[SensorDevice]:
        self.sensors = []
        base_lat, base_lon = 40.7128, -74.0060  # NYC

        cluster_centers = [
            (base_lat + random.uniform(-0.5, 0.5), base_lon + random.uniform(-0.5, 0.5))
            for _ in range(num_clusters)
        ]

        for i in range(num_sensors):
            cluster = random.choice(cluster_centers)
            sensor_type, unit, min_val, max_val, noise, rate = random.choice(self.SENSOR_TYPES)

            sensor = SensorDevice(
                id=f"sensor_{i:04d}",
                type=sensor_type,
                model=f"CS-{random.choice(['100', '200', '500', '1000'])}-{sensor_type.value[:2].upper()}",
                firmware=f"v{random.randint(1, 3)}.{random.randint(0, 9)}.{random.randint(0, 99)}",
                protocol=random.choice(list(SensorProtocol)),
                position=GeoPosition(
                    latitude=cluster[0] + random.uniform(-0.1, 0.1),
                    longitude=cluster[1] + random.uniform(-0.1, 0.1),
                    altitude=random.uniform(0, 100),
                ),
                battery_level=random.uniform(15, 100),
                signal_strength=random.uniform(-90, -40),
                sampling_rate=rate,
                accuracy=random.uniform(0.9, 0.99),
                range=random.uniform(50, 500),
                last_calibration=f"2024-{random.randint(1,12):02d}-{random.randint(1,28):02d}",
                status=random.choices(["online", "online", "online", "offline", "low_battery"],
                                       weights=[0.7, 0.15, 0.05, 0.05, 0.05])[0],
            )
            self.sensors.append(sensor)
            self._base_values[sensor.id] = random.uniform(min_val + (max_val - min_val) * 0.3,
                                                           max_val - (max_val - min_val) * 0.3)

        return self.sensors

    def generate_edge_nodes(self, num_nodes: int = 5) -> List[EdgeNode]:
        profiles = list(EdgeComputeProfile)
        nodes = []
        for i in range(num_nodes):
            nodes.append(EdgeNode(
                id=f"edge_{i:03d}",
                name=f"Edge-Node-{chr(65 + i)}",
                position=GeoPosition(
                    latitude=40.7128 + random.uniform(-0.3, 0.3),
                    longitude=-74.0060 + random.uniform(-0.3, 0.3),
                ),
                compute_profile=random.choice(profiles),
                cpu=random.uniform(0.1, 0.9),
                memory=random.uniform(0.1, 0.8),
                storage=random.uniform(0.1, 0.7),
                sensors=[s.id for s in random.sample(self.sensors, random.randint(5, 20))],
                models=random.sample(["anomaly_detection", "traffic_prediction", "predictive_maintenance"],
                                     random.randint(1, 3)),
                uptime=random.uniform(1000, 1000000),
                temperature=random.uniform(35, 75),
                status=random.choices(["active", "active", "active", "idle", "overloaded"],
                                      weights=[0.6, 0.1, 0.1, 0.1, 0.1])[0],
            ))
        return nodes

    def simulate_telemetry(self, sensor_id: str) -> SensorTelemetry:
        sensor = next((s for s in self.sensors if s.id == sensor_id), None)
        if not sensor:
            raise ValueError(f"Sensor {sensor_id} not found")

        base = self._base_values.get(sensor_id, 50)
        hour = (time.time() % 86400) / 3600

        # Diurnal pattern
        diurnal = 10 * math.sin((hour - 14) * math.pi / 12) if sensor.type in [
            SensorType.TEMPERATURE, SensorType.ENERGY] else 0
        # Random noise
        noise = random.gauss(0, sensor.type.value.__hash__() % 10) if sensor.type else 0
        # Sensor drift
        drift = 0.001 * (time.time() - self._time) % 5

        value = base + diurnal + noise * 0.1 + drift
        confidence = sensor.accuracy * random.uniform(0.95, 1.0)

        unit_map = {
            SensorType.TEMPERATURE: "°C", SensorType.HUMIDITY: "%", SensorType.PRESSURE: "hPa",
            SensorType.AIR_QUALITY: "AQI", SensorType.NOISE: "dB", SensorType.VIBRATION: "mm/s",
            SensorType.TRAFFIC: "veh/h", SensorType.WATER_LEVEL: "m", SensorType.ENERGY: "kW",
        }

        # Occasional anomaly
        if random.random() < 0.02:
            value *= random.uniform(1.5, 3.0)
            confidence *= 0.5

        return SensorTelemetry(
            sensor_id=sensor_id,
            timestamp=time.time(),
            value=round(value, 2),
            unit=unit_map.get(sensor.type, ""),
            quality=random.uniform(0.85, 1.0),
            confidence=round(min(confidence, 1.0), 4),
        )

    def stream_telemetry(self, batch_size: int = 10) -> Generator[List[SensorTelemetry], None, None]:
        while True:
            batch = []
            sensors = random.sample(self.sensors, min(batch_size, len(self.sensors)))
            for sensor in sensors:
                if sensor.status == "online":
                    batch.append(self.simulate_telemetry(sensor.id))
            yield batch
            time.sleep(1)
