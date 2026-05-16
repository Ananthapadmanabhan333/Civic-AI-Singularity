export type AirQualityIndex = 'good' | 'moderate' | 'unhealthy_sensitive' | 'unhealthy' | 'very_unhealthy' | 'hazardous';
export type WeatherAlert = 'none' | 'advisory' | 'watch' | 'warning' | 'emergency';

export interface AirQualityStatus {
  stationId: string;
  region: string;
  position: GeoPosition;
  aqi: number;
  aqiCategory: AirQualityIndex;
  pm25: number;
  pm10: number;
  o3: number;
  no2: number;
  so2: number;
  co: number;
  timestamp: string;
  forecast: AirQualityForecast[];
}

export interface AirQualityForecast {
  timestamp: string;
  predictedAqi: number;
  predictedCategory: AirQualityIndex;
  confidence: number;
}

export interface WeatherConditions {
  stationId: string;
  region: string;
  temperature: number;
  feelsLike: number;
  humidity: number;
  pressure: number;
  windSpeed: number;
  windDirection: number;
  precipitation: number;
  precipitationType: 'rain' | 'snow' | 'sleet' | 'hail' | 'none';
  visibility: number;
  uvIndex: number;
  cloudCover: number;
  alert: WeatherAlert;
  alertDescription?: string;
  timestamp: string;
  forecast: WeatherForecast[];
}

export interface WeatherForecast {
  timestamp: string;
  temperature: number;
  precipitation: number;
  windSpeed: number;
  alert: WeatherAlert;
}

export interface WaterBodyStatus {
  id: string;
  name: string;
  type: 'river' | 'lake' | 'reservoir' | 'coastal' | 'groundwater';
  position: GeoPosition;
  waterLevel: number;
  floodRisk: RiskLevel;
  temperature: number;
  ph: number;
  dissolvedOxygen: number;
  turbidity: number;
  pollutionLevel: RiskLevel;
  algalBloom: boolean;
  flowRate: number;
}

export interface NoisePollutionStatus {
  zoneId: string;
  region: string;
  currentDb: number;
  averageDb: number;
  peakDb: number;
  sourceBreakdown: Record<string, number>;
  threshold: number;
  exceedsLimit: boolean;
  timestamp: string;
}

export interface GreenSpaceStatus {
  zoneId: string;
  name: string;
  area: number;
  vegetationIndex: number;
  treeCoverage: number;
  carbonSequestration: number;
  airPurification: number;
  temperatureRegulation: number;
  healthScore: number;
}

export interface EnvironmentalMetrics {
  airQuality: number;
  waterQuality: number;
  noiseLevel: number;
  greenCoverage: number;
  carbonFootprint: number;
  renewableEnergy: number;
  wasteRecycling: number;
  biodiversity: number;
  overallHealth: number;
}

export interface EnvironmentalAlert {
  id: string;
  type: 'air_pollution' | 'water_contamination' | 'flood' | 'heatwave' | 'storm' | 'wildfire' | 'chemical_spill';
  severity: AlertSeverity;
  region: string;
  position: GeoPosition;
  affectedArea: GeoPosition[];
  description: string;
  timestamp: string;
  predictedPath?: GeoPosition[];
  affectedPopulation: number;
  status: 'active' | 'monitoring' | 'resolved';
}
