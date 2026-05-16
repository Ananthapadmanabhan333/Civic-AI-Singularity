from dataclasses import dataclass, field
from typing import Optional
from enum import Enum
import time

class SensorType(str, Enum):
    TEMPERATURE = "temperature"
    HUMIDITY = "humidity"
    PRESSURE = "pressure"
    AIR_QUALITY = "air_quality"
    NOISE = "noise"
    VIBRATION = "vibration"
    MOTION = "motion"
    TRAFFIC = "traffic"
    WATER_LEVEL = "water_level"
    WATER_QUALITY = "water_quality"
    ENERGY = "energy"
    GAS = "gas"
    LIGHT = "light"
    RADIATION = "radiation"
    STRUCTURAL = "structural"
    PROXIMITY = "proximity"
    GPS = "gps"

class SensorProtocol(str, Enum):
    MQTT = "mqtt"
    COAP = "coap"
    HTTP = "http"
    LORAWAN = "lorawan"
    ZIGBEE = "zigbee"
    BLE = "ble"
    NBIOT = "nbiot"
    LTE_M = "lte_m"

class EdgeComputeProfile(str, Enum):
    TINY = "tiny"
    SMALL = "small"
    MEDIUM = "medium"
    LARGE = "large"
    INFERENCE = "inference"

@dataclass
class GeoPosition:
    latitude: float
    longitude: float
    altitude: float = 0.0

@dataclass
class SensorDevice:
    id: str
    type: SensorType
    model: str
    firmware: str
    protocol: SensorProtocol
    position: GeoPosition
    battery_level: float = 100.0
    signal_strength: float = -65.0
    sampling_rate: int = 60
    accuracy: float = 0.95
    range: float = 100.0
    last_calibration: str = ""
    status: str = "online"

@dataclass
class SensorTelemetry:
    sensor_id: str
    timestamp: float
    value: float
    unit: str
    quality: float = 1.0
    confidence: float = 1.0
    metadata: dict = field(default_factory=dict)

@dataclass
class EdgeNode:
    id: str
    name: str
    position: GeoPosition
    compute_profile: EdgeComputeProfile
    cpu: float = 0.0
    memory: float = 0.0
    storage: float = 0.0
    sensors: list = field(default_factory=list)
    models: list = field(default_factory=list)
    uptime: float = 0.0
    temperature: float = 40.0
    status: str = "active"

@dataclass
class SensorCluster:
    id: str
    region: str
    center: GeoPosition
    devices: list = field(default_factory=list)
    edge_nodes: list = field(default_factory=list)
    topology: str = "mesh"
    aggregate_data_rate: float = 0.0
    health: float = 1.0

@dataclass
class IoTNetworkStatus:
    total_devices: int = 0
    online_devices: int = 0
    active_edges: int = 0
    total_data_rate: float = 0.0
    average_latency: float = 0.0
    bandwidth_utilization: float = 0.0
    battery_distribution: dict = field(default_factory=dict)
    protocol_breakdown: dict = field(default_factory=dict)
