export type RoadType = 'highway' | 'arterial' | 'collector' | 'local' | 'pedestrian' | 'cycle';
export type TrafficCondition = 'free_flow' | 'moderate' | 'heavy' | 'congested' | 'gridlock';
export type TransitMode = 'bus' | 'train' | 'metro' | 'tram' | 'ferry' | 'autonomous_vehicle';

export interface TrafficFlowState {
  id: string;
  roadId: string;
  roadName: string;
  roadType: RoadType;
  condition: TrafficCondition;
  averageSpeed: number;
  travelTime: number;
  freeFlowTravelTime: number;
  congestionIndex: number;
  volume: number;
  capacity: number;
  density: number;
  queueLength: number;
  delay: number;
  coordinates: GeoPosition[];
  lastUpdated: string;
}

export interface IntersectionStatus {
  id: string;
  name: string;
  position: GeoPosition;
  signalPhase: string;
  cycleLength: number;
  volumeByDirection: Record<string, number>;
  waitTime: number;
  optimizationScore: number;
  adaptiveMode: boolean;
  lastOptimized: string;
}

export interface TrafficForecast {
  roadId: string;
  timestamp: string;
  predictedCondition: TrafficCondition;
  predictedVolume: number;
  predictedSpeed: number;
  confidence: number;
  horizon: '15min' | '30min' | '1hour' | '2hours' | '4hours' | '24hours';
}

export interface CongestionHotspot {
  id: string;
  region: string;
  center: GeoPosition;
  radius: number;
  severity: RiskLevel;
  affectedRoads: string[];
  averageDelay: number;
  trend: 'worsening' | 'stable' | 'improving';
  since: string;
}

export interface PublicTransitStatus {
  routes: TransitRoute[];
  fleetStatus: FleetStatus;
  ridership: RidershipData;
  delays: TransitDelay[];
  occupancy: TransitOccupancy;
}

export interface TransitRoute {
  id: string;
  name: string;
  mode: TransitMode;
  stops: GeoPosition[];
  schedule: ScheduleEntry[];
  onTimePerformance: number;
  averageHeadway: number;
}

export interface ScheduleEntry {
  stopId: string;
  scheduledArrival: string;
  estimatedArrival: string;
  status: 'on_time' | 'delayed' | 'cancelled';
  delayMinutes: number;
}

export interface FleetStatus {
  totalVehicles: number;
  activeVehicles: number;
  maintenanceVehicles: number;
  autonomousVehicles: number;
  averageAge: number;
  evPercentage: number;
}

export interface RidershipData {
  totalBoardings: number;
  averageLoad: number;
  peakLoad: number;
  capacityUtilization: number;
  satisfactionScore: number;
}

export interface TransitDelay {
  routeId: string;
  stopId: string;
  delayMinutes: number;
  cause: string;
  estimatedResolution: string;
}

export interface TransitOccupancy {
  routeId: string;
  vehicleId: string;
  occupancyLevel: 'empty' | 'moderate' | 'crowded' | 'full';
  passengerCount: number;
  capacity: number;
}

export interface EmergencyRoute {
  id: string;
  type: 'ambulance' | 'fire' | 'police' | 'disaster_response';
  origin: GeoPosition;
  destination: GeoPosition;
  waypoints: GeoPosition[];
  currentPosition: GeoPosition;
  estimatedArrival: string;
  priority: number;
  trafficCondition: TrafficCondition;
  optimizedPath: GeoPosition[];
  alternativeRoutes: GeoPosition[][];
  status: 'en_route' | 'on_scene' | 'returning' | 'completed';
}

export interface TransportationNetworkMetrics {
  averageSpeed: number;
  totalDelay: number;
  congestionIndex: number;
  networkEfficiency: number;
  publicTransitModalShare: number;
  averageCommuteTime: number;
  carbonEmissions: number;
  accidentRate: number;
  roadQuality: number;
  infrastructureHealth: number;
}
