import { GeoPosition, GeoBounds, RiskLevel, AlertSeverity, TimeSeriesPoint, InfrastructureSector } from './types/civic';

export function calculateDistance(a: GeoPosition, b: GeoPosition): number {
  const R = 6371e3;
  const φ1 = (a.latitude * Math.PI) / 180;
  const φ2 = (b.latitude * Math.PI) / 180;
  const Δφ = ((b.latitude - a.latitude) * Math.PI) / 180;
  const Δλ = ((b.longitude - a.longitude) * Math.PI) / 180;
  const a2 = Math.sin(Δφ / 2) ** 2 + Math.cos(φ1) * Math.cos(φ2) * Math.sin(Δλ / 2) ** 2;
  return R * 2 * Math.atan2(Math.sqrt(a2), Math.sqrt(1 - a2));
}

export function calculateBearing(a: GeoPosition, b: GeoPosition): number {
  const φ1 = (a.latitude * Math.PI) / 180;
  const φ2 = (b.latitude * Math.PI) / 180;
  const Δλ = ((b.longitude - a.longitude) * Math.PI) / 180;
  const x = Math.sin(Δλ) * Math.cos(φ2);
  const y = Math.cos(φ1) * Math.sin(φ2) - Math.sin(φ1) * Math.cos(φ2) * Math.cos(Δλ);
  return ((Math.atan2(x, y) * 180) / Math.PI + 360) % 360;
}

export function geoInterpolate(a: GeoPosition, b: GeoPosition, t: number): GeoPosition {
  return {
    latitude: a.latitude + (b.latitude - a.latitude) * t,
    longitude: a.longitude + (b.longitude - a.longitude) * t,
  };
}

export function isWithinBounds(pos: GeoPosition, bounds: GeoBounds): boolean {
  return (
    pos.latitude >= bounds.south &&
    pos.latitude <= bounds.north &&
    pos.longitude >= bounds.west &&
    pos.longitude <= bounds.east
  );
}

export function generateId(prefix: string = 'civic'): string {
  return `${prefix}_${Date.now()}_${Math.random().toString(36).substring(2, 9)}`;
}

export function calculateAnomalyScore(value: number, mean: number, stdDev: number): number {
  const zScore = Math.abs((value - mean) / stdDev);
  return Math.min(1, zScore / 3);
}

export function movingAverage(values: number[], window: number): number[] {
  const result: number[] = [];
  for (let i = 0; i < values.length; i++) {
    const start = Math.max(0, i - window + 1);
    const slice = values.slice(start, i + 1);
    result.push(slice.reduce((a, b) => a + b, 0) / slice.length);
  }
  return result;
}

export function exponentialSmoothing(values: number[], alpha: number = 0.3): number[] {
  const result: number[] = [values[0]];
  for (let i = 1; i < values.length; i++) {
    result.push(alpha * values[i] + (1 - alpha) * result[i - 1]);
  }
  return result;
}

export function riskToColor(risk: RiskLevel): string {
  const colors: Record<RiskLevel, string> = {
    low: '#22c55e', moderate: '#84cc16', elevated: '#f59e0b',
    high: '#f97316', severe: '#ef4444', critical: '#dc2626',
  };
  return colors[risk];
}

export function severityToColor(severity: AlertSeverity): string {
  const colors: Record<AlertSeverity, string> = {
    info: '#3b82f6', warning: '#f59e0b', error: '#f97316',
    critical: '#ef4444', emergency: '#dc2626',
  };
  return colors[severity];
}

export function aggregateTimeSeries(points: TimeSeriesPoint[], interval: string): TimeSeriesPoint[] {
  const buckets = new Map<string, number[]>();
  for (const point of points) {
    const key = bucketKey(point.timestamp, interval);
    if (!buckets.has(key)) buckets.set(key, []);
    buckets.get(key)!.push(point.value);
  }
  return Array.from(buckets.entries()).map(([key, values]) => ({
    timestamp: key,
    value: values.reduce((a, b) => a + b, 0) / values.length,
  }));
}

function bucketKey(timestamp: string, interval: string): string {
  const date = new Date(timestamp);
  switch (interval) {
    case '1m': return `${date.getFullYear()}-${date.getMonth()}-${date.getDate()}-${date.getHours()}-${date.getMinutes()}`;
    case '5m': return `${date.getFullYear()}-${date.getMonth()}-${date.getDate()}-${date.getHours()}-${Math.floor(date.getMinutes() / 5) * 5}`;
    case '1h': return `${date.getFullYear()}-${date.getMonth()}-${date.getDate()}-${date.getHours()}`;
    case '1d': return `${date.getFullYear()}-${date.getMonth()}-${date.getDate()}`;
    default: return timestamp;
  }
}

export function formatBytes(bytes: number): string {
  if (bytes === 0) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB', 'TB', 'PB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return `${(bytes / Math.pow(k, i)).toFixed(2)} ${sizes[i]}`;
}

export function formatDuration(ms: number): string {
  const seconds = Math.floor(ms / 1000);
  const minutes = Math.floor(seconds / 60);
  const hours = Math.floor(minutes / 60);
  const days = Math.floor(hours / 24);
  if (days > 0) return `${days}d ${hours % 24}h`;
  if (hours > 0) return `${hours}h ${minutes % 60}m`;
  if (minutes > 0) return `${minutes}m ${seconds % 60}s`;
  return `${seconds}s`;
}

export function clamp(value: number, min: number, max: number): number {
  return Math.max(min, Math.min(max, value));
}

export function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * t;
}

export function smoothstep(t: number): number {
  return t * t * (3 - 2 * t);
}
