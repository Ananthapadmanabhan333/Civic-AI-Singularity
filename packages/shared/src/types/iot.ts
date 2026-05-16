export type SensorType = 'temperature' | 'humidity' | 'pressure' | 'air_quality' | 'noise' | 'vibration' | 'motion' |
  'traffic' | 'water_level' | 'water_quality' | 'energy' | 'gas' | 'light' | 'radiation' | 'structural' | 'proximity' | 'gps';
export type SensorProtocol = 'mqtt' | 'coap' | 'http' | 'lorawan' | 'zigbee' | 'ble' | 'nbiot' | 'lte_m';
export type EdgeComputeProfile = 'tiny' | 'small' | 'medium' | 'large' | 'inference';

export interface SensorDevice {
  id: string;
  type: SensorType;
  model: string;
  firmware: string;
  protocol: SensorProtocol;
  batteryLevel: number;
  signalStrength: number;
  samplingRate: number;
  accuracy: number;
  range: number;
  lastCalibration: string;
  status: 'online' | 'offline' | 'error' | 'low_battery' | 'maintenance';
}

export interface SensorTelemetry {
  sensorId: string;
  timestamp: string;
  value: number;
  unit: string;
  quality: number;
  confidence: number;
  metadata?: Record<string, unknown>;
}

export interface EdgeNode {
  id: string;
  name: string;
  position: GeoPosition;
  computeProfile: EdgeComputeProfile;
  cpu: number;
  memory: number;
  storage: number;
  sensors: string[];
  models: string[];
  uptime: number;
  temperature: number;
  status: 'active' | 'idle' | 'overloaded' | 'offline';
}

export interface EdgeInferenceResult {
  id: string;
  edgeNodeId: string;
  modelId: string;
  inputHash: string;
  output: Record<string, unknown>;
  confidence: number;
  latency: number;
  timestamp: string;
  requiresUpload: boolean;
}

export interface IoTNetworkStatus {
  totalDevices: number;
  onlineDevices: number;
  activeEdges: number;
  totalDataRate: number;
  averageLatency: number;
  bandwidthUtilization: number;
  batteryDistribution: Record<string, number>;
  protocolBreakdown: Record<string, number>;
}

export interface SensorCluster {
  id: string;
  region: string;
  center: GeoPosition;
  devices: SensorDevice[];
  edgeNodes: EdgeNode[];
  topology: 'star' | 'mesh' | 'tree';
  aggregateDataRate: number;
  health: number;
}
