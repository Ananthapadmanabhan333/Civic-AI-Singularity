export type GridType = 'transmission' | 'distribution' | 'microgrid' | 'renewable' | 'storage';
export type PlantType = 'solar' | 'wind' | 'thermal' | 'hydro' | 'nuclear' | 'biomass' | 'geothermal';

export interface SmartGridStatus {
  id: string;
  name: string;
  type: GridType;
  region: string;
  frequency: number;
  voltage: number;
  totalGeneration: number;
  totalLoad: number;
  renewablePercentage: number;
  batteryStorage: number;
  peakDemand: number;
  forecastedDemand: number;
  health: number;
  anomalies: GridAnomaly[];
  lastUpdated: string;
}

export interface GridAnomaly {
  id: string;
  type: 'overload' | 'frequency_drop' | 'voltage_sag' | 'harmonic_distortion' | 'islanding' | 'outage';
  severity: RiskLevel;
  location: GeoPosition;
  timestamp: string;
  duration: number;
  affectedCustomers: number;
  resolved: boolean;
}

export interface WaterDistributionStatus {
  zone: string;
  flowRate: number;
  pressure: number;
  quality: WaterQualityMetrics;
  reservoir: ReservoirStatus;
  consumption: number;
  forecastedDemand: number;
  leakDetected: boolean;
  anomalies: WaterAnomaly[];
}

export interface WaterQualityMetrics {
  ph: number;
  turbidity: number;
  chlorine: number;
  tds: number;
  temperature: number;
  bacteriaCount: number;
  overallScore: number;
}

export interface ReservoirStatus {
  id: string;
  name: string;
  capacity: number;
  currentLevel: number;
  inflow: number;
  outflow: number;
  status: 'normal' | 'low' | 'critical' | 'overflow';
}

export interface WaterAnomaly {
  type: 'leak' | 'contamination' | 'pressure_drop' | 'burst' | 'quality_degradation';
  location: GeoPosition;
  severity: RiskLevel;
  timestamp: string;
}

export interface WasteManagementStatus {
  facilities: WasteFacility[];
  collectionZones: CollectionZone[];
  processingRate: number;
  recyclingRate: number;
  landfillCapacity: number;
  forecastedWaste: number;
}

export interface WasteFacility {
  id: string;
  type: 'recycling' | 'treatment' | 'landfill' | 'incineration' | 'composting';
  capacity: number;
  currentLoad: number;
  operationalStatus: 'active' | 'maintenance' | 'at_capacity' | 'offline';
  emissions: number;
}

export interface CollectionZone {
  zoneId: string;
  fillLevels: Record<string, number>;
  collectionFrequency: number;
  lastCollected: string;
  optimizedRoute: GeoPosition[];
}

export interface HealthcareInfrastructure {
  facilities: HealthcareFacility[];
  bedOccupancy: number;
  emergencyCapacity: number;
  icuCapacity: number;
  ambulanceAvailability: number;
  diseaseOutbreaks: OutbreakAlert[];
  resourceStatus: MedicalResourceStatus;
}

export interface HealthcareFacility {
  id: string;
  name: string;
  type: 'hospital' | 'clinic' | 'emergency_center' | 'specialty';
  position: GeoPosition;
  beds: number;
  occupiedBeds: number;
  icuBeds: number;
  occupiedIcu: number;
  emergencyRoomWait: number;
  status: 'operational' | 'overloaded' | 'emergency_only' | 'closed';
}

export interface OutbreakAlert {
  disease: string;
  region: string;
  cases: number;
  growthRate: number;
  r0: number;
  severity: RiskLevel;
  timestamp: string;
}

export interface MedicalResourceStatus {
  ventilators: number;
  vaccines: number;
  bloodSupply: number;
  ppe: number;
  criticalSupplies: number;
}

export interface InfrastructureHealthReport {
  sector: string;
  overallHealth: number;
  componentHealth: Record<string, number>;
  risks: InfrastructureRisk[];
  recommendations: string[];
  predictedFailures: PredictedFailure[];
  resilienceScore: number;
}

export interface InfrastructureRisk {
  id: string;
  type: string;
  probability: number;
  impact: number;
  riskScore: number;
  mitigationActions: string[];
  timeToCritical: number;
}

export interface PredictedFailure {
  componentId: string;
  componentName: string;
  failureType: string;
  probability: number;
  estimatedTimeToFailure: string;
  recommendedAction: string;
}

export interface InfrastructureResilienceMetrics {
  redundancyScore: number;
  recoveryTime: number;
  backupCoverage: number;
  failoverReadiness: number;
  cascadeRisk: number;
  robustnessIndex: number;
}
