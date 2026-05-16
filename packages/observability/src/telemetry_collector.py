import os
import time
import json
import asyncio
import logging
import statistics
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from collections import defaultdict, deque

from .metrics import CivicMetricsRegistry
from .tracing import get_tracer, trace_anomaly

logger = logging.getLogger(__name__)


@dataclass
class TelemetryPoint:
    timestamp: datetime
    source_id: str
    source_type: str
    metric_name: str
    metric_value: float
    unit: Optional[str] = None
    tags: Dict[str, str] = field(default_factory=dict)
    quality: float = 1.0


@dataclass
class HealthScore:
    sector: str
    overall_health: float
    component_count: int
    healthy_count: int
    degraded_count: int
    failed_count: int
    anomalies_detected: int
    resilience_score: float
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.UTC))


@dataclass
class AnomalyReport:
    anomaly_id: str
    source_id: str
    source_type: str
    anomaly_type: str
    severity: float
    details: Dict[str, Any]
    detected_at: datetime = field(default_factory=lambda: datetime.now(timezone.UTC))
    acknowledged: bool = False
    resolved: bool = False


@dataclass
class OperationalInsight:
    insight_id: str
    category: str
    title: str
    description: str
    severity: str
    affected_sectors: List[str]
    recommendation: str
    generated_at: datetime = field(default_factory=lambda: datetime.now(timezone.UTC))


class TelemetryCollector:
    def __init__(
        self,
        service_name: str,
        metrics_registry: Optional[CivicMetricsRegistry] = None,
        window_size_seconds: int = 300,
        anomaly_threshold: float = 2.5,
        health_decay_minutes: int = 15,
    ):
        self.service_name = service_name
        self.metrics = metrics_registry or CivicMetricsRegistry(service_name)
        self.tracer = get_tracer(service_name)
        self.window_size = timedelta(seconds=window_size_seconds)
        self.anomaly_threshold = anomaly_threshold
        self.health_decay = timedelta(minutes=health_decay_minutes)

        self._buffer: deque = deque(maxlen=10000)
        self._health_scores: Dict[str, HealthScore] = {}
        self._anomalies: List[AnomalyReport] = []
        self._insights: List[OperationalInsight] = []
        self._baselines: Dict[str, Dict[str, float]] = defaultdict(dict)
        self._running_stats: Dict[str, deque] = defaultdict(lambda: deque(maxlen=1000))
        self._collectors: Dict[str, Callable] = {}
        self._running = False

    def register_collector(self, name: str, collector_fn: Callable):
        self._collectors[name] = collector_fn

    async def start(self, interval_seconds: int = 10):
        self._running = True
        logger.info(f"Telemetry collector started, interval={interval_seconds}s")
        while self._running:
            try:
                await self._collect_cycle()
            except Exception as e:
                logger.error(f"Collection cycle error: {e}")
            await asyncio.sleep(interval_seconds)

    def stop(self):
        self._running = False

    async def _collect_cycle(self):
        for name, collector_fn in self._collectors.items():
            try:
                if asyncio.iscoroutinefunction(collector_fn):
                    data = await collector_fn()
                else:
                    data = collector_fn()
                if data:
                    for point in data if isinstance(data, list) else [data]:
                        self.ingest(point)
            except Exception as e:
                logger.warning(f"Collector '{name}' failed: {e}")

        self._compute_health_scores()
        self._detect_anomalies()
        self._generate_insights()

    def ingest(self, point: TelemetryPoint):
        self._buffer.append(point)
        key = f"{point.source_id}:{point.metric_name}"
        self._running_stats[key].append(point.metric_value)
        self.metrics.record_telemetry_ingestion(
            source_type=point.source_type,
            source_id=point.source_id,
            metric_name=point.metric_name,
            classification=point.tags.get("classification", "internal"),
            region=point.tags.get("region", "unknown"),
        )

    def ingest_batch(self, points: List[TelemetryPoint]):
        for point in points:
            self.ingest(point)

    def _compute_health_scores(self):
        sectors = self._get_active_sectors()
        for sector in sectors:
            sector_points = [p for p in list(self._buffer) if p.tags.get("sector") == sector]
            if not sector_points:
                continue

            recent_points = [p for p in sector_points if p.timestamp > datetime.now(timezone.UTC) - self.health_decay]
            if not recent_points:
                continue

            metric_values = defaultdict(list)
            for p in recent_points:
                metric_values[p.metric_name].append(p.metric_value)

            component_count = len(set(p.source_id for p in recent_points))
            health_values = []

            for metric_name, values in metric_values.items():
                if metric_name in ("health", "health_score", "uptime_ratio"):
                    health_values.extend(values)

            avg_health = statistics.mean(health_values) if health_values else 1.0
            healthy_count = sum(1 for v in health_values if v >= 0.9)
            degraded_count = sum(1 for v in health_values if 0.5 <= v < 0.9)
            failed_count = sum(1 for v in health_values if v < 0.5)

            sector_anomalies = len([a for a in self._anomalies if a.details.get("sector") == sector and not a.resolved])

            resilience = self._compute_resilience_score(sector, component_count, avg_health, sector_anomalies)

            score = HealthScore(
                sector=sector,
                overall_health=round(avg_health, 4),
                component_count=component_count,
                healthy_count=healthy_count,
                degraded_count=degraded_count,
                failed_count=failed_count,
                anomalies_detected=sector_anomalies,
                resilience_score=round(resilience, 4),
            )
            self._health_scores[sector] = score
            self.metrics.record_infrastructure_health(
                sector=sector, node_id="aggregate", node_type="sector",
                region=recent_points[0].tags.get("region", "unknown"),
                health=avg_health,
            )

    def _compute_resilience_score(self, sector: str, component_count: int, avg_health: float, anomaly_count: int) -> float:
        health_factor = avg_health
        redundancy_factor = min(1.0, component_count / 10) if component_count > 0 else 0.5
        anomaly_penalty = max(0, 1.0 - (anomaly_count * 0.1))
        return health_factor * 0.5 + redundancy_factor * 0.3 + anomaly_penalty * 0.2

    def _detect_anomalies(self):
        for key, values in self._running_stats.items():
            if len(values) < 10:
                continue

            source_id, metric_name = key.split(":", 1)
            current_value = values[-1]
            mean = statistics.mean(list(values)[:-1])
            stdev = statistics.stdev(list(values)[:-1]) if len(values) > 2 else 0

            if stdev > 0:
                z_score = abs(current_value - mean) / stdev
                if z_score > self.anomaly_threshold and not self._recently_flagged(key):
                    severity = min(1.0, (z_score - self.anomaly_threshold) / 5.0)
                    anomaly = AnomalyReport(
                        anomaly_id=f"anomaly_{int(time.time())}_{source_id}",
                        source_id=source_id,
                        source_type=self._get_source_type(source_id),
                        anomaly_type="statistical_outlier",
                        severity=round(severity, 4),
                        details={
                            "metric": metric_name,
                            "current_value": current_value,
                            "mean": round(mean, 4),
                            "stdev": round(stdev, 4),
                            "z_score": round(z_score, 4),
                            "sector": self._get_source_sector(source_id),
                            "region": self._get_source_region(source_id),
                        },
                    )
                    self._anomalies.append(anomaly)
                    self.metrics.record_anomaly(
                        anomaly_type="statistical_outlier",
                        source_type=anomaly.source_type,
                        severity=severity,
                        sector=anomaly.details.get("sector", "unknown"),
                        region=anomaly.details.get("region", "unknown"),
                        method="z_score",
                    )
                    trace_anomaly(
                        tracer=self.tracer,
                        source_id=source_id,
                        anomaly_type="statistical_outlier",
                        severity=severity,
                        details=anomaly.details,
                    )

    def _recently_flagged(self, key: str, window_minutes: int = 5) -> bool:
        cutoff = datetime.now(timezone.UTC) - timedelta(minutes=window_minutes)
        source_id = key.split(":", 1)[0]
        return any(
            a.source_id == source_id and a.detected_at > cutoff
            for a in self._anomalies
        )

    def _generate_insights(self):
        now = datetime.now(timezone.UTC)
        for sector, score in self._health_scores.items():
            if score.overall_health < 0.5:
                insight = OperationalInsight(
                    insight_id=f"insight_{int(time.time())}_{sector}",
                    category="health_degradation",
                    title=f"Critical health degradation in {sector} sector",
                    description=f"Sector {sector} has overall health score of {score.overall_health} with {score.failed_count} failed components",
                    severity="critical",
                    affected_sectors=[sector],
                    recommendation=f"Immediate investigation required for {sector} sector. Check failed components and degrade mitigation.",
                )
                self._insights.append(insight)

            elif score.overall_health < 0.7:
                insight = OperationalInsight(
                    insight_id=f"insight_{int(time.time())}_{sector}",
                    category="health_warning",
                    title=f"Degraded health in {sector} sector",
                    description=f"Sector {sector} health at {score.overall_health} with {score.degraded_count} degraded components",
                    severity="warning",
                    affected_sectors=[sector],
                    recommendation=f"Review {sector} sector components. Consider proactive maintenance.",
                )
                self._insights.append(insight)

            if score.resilience_score < 0.5:
                insight = OperationalInsight(
                    insight_id=f"insight_resilience_{int(time.time())}_{sector}",
                    category="resilience_risk",
                    title=f"Low resilience score in {sector} sector",
                    description=f"Sector resilience at {score.resilience_score}, indicating vulnerability to cascading failures",
                    severity="warning",
                    affected_sectors=[sector],
                    recommendation="Increase redundancy and review disaster recovery plans for the sector.",
                )
                self._insights.append(insight)

        unresolved_high = [a for a in self._anomalies if a.severity > 0.7 and not a.resolved]
        if len(unresolved_high) > 5:
            insight = OperationalInsight(
                insight_id=f"insight_anomaly_storm_{int(time.time())}",
                category="anomaly_storm",
                title="High volume of critical anomalies detected",
                description=f"{len(unresolved_high)} unresolved high-severity anomalies across the platform",
                severity="critical",
                affected_sectors=list(set(a.details.get("sector", "unknown") for a in unresolved_high)),
                recommendation="Activate incident response. Prioritize anomaly investigation and resolution.",
            )
            self._insights.append(insight)

        self._insights = self._insights[-100:]

    def get_health_scores(self, sector: Optional[str] = None) -> Dict[str, HealthScore]:
        if sector:
            return {sector: self._health_scores[sector]} if sector in self._health_scores else {}
        return dict(self._health_scores)

    def get_anomalies(
        self,
        limit: int = 100,
        min_severity: float = 0.0,
        unresolved_only: bool = False,
    ) -> List[AnomalyReport]:
        filtered = [a for a in self._anomalies if a.severity >= min_severity]
        if unresolved_only:
            filtered = [a for a in filtered if not a.resolved]
        return sorted(filtered, key=lambda a: a.detected_at, reverse=True)[:limit]

    def get_insights(self, limit: int = 50) -> List[OperationalInsight]:
        return sorted(self._insights, key=lambda i: i.generated_at, reverse=True)[:limit]

    def get_aggregate_health(self) -> float:
        if not self._health_scores:
            return 1.0
        return statistics.mean(s.overall_health for s in self._health_scores.values())

    def get_societal_health(self) -> Dict[str, float]:
        dimensions = ["infrastructure", "environment", "transportation", "governance", "safety"]
        health = {}
        for dim in dimensions:
            dim_sectors = [s for s in self._health_scores.values() if s.sector == dim]
            health[dim] = statistics.mean(s.overall_health for s in dim_sectors) if dim_sectors else 1.0
            self.metrics.record_societal_health(
                sector=dim, dimension=dim, region="national",
                method="sector_aggregation", score=health[dim],
            )
        return health

    def get_incident_count(self) -> int:
        return len([a for a in self._anomalies if not a.resolved])

    def get_service_status_summary(self) -> Dict[str, Any]:
        return {
            "service_name": self.service_name,
            "collector_uptime_seconds": time.time() - self._start_time if hasattr(self, "_start_time") else 0,
            "buffered_points": len(self._buffer),
            "active_sectors": list(self._health_scores.keys()),
            "aggregate_health": self.get_aggregate_health(),
            "societal_health": self.get_societal_health(),
            "active_anomalies": self.get_incident_count(),
            "total_anomalies_detected": len(self._anomalies),
            "recent_insights": len(self._insights),
            "collectors_registered": len(self._collectors),
            "last_collection_time": datetime.now(timezone.UTC).isoformat(),
        }

    def acknowledge_anomaly(self, anomaly_id: str) -> bool:
        for anomaly in self._anomalies:
            if anomaly.anomaly_id == anomaly_id:
                anomaly.acknowledged = True
                return True
        return False

    def resolve_anomaly(self, anomaly_id: str) -> bool:
        for anomaly in self._anomalies:
            if anomaly.anomaly_id == anomaly_id:
                anomaly.resolved = True
                return True
        return False

    def _get_active_sectors(self) -> List[str]:
        sectors = set()
        for p in list(self._buffer):
            sector = p.tags.get("sector")
            if sector:
                sectors.add(sector)
        return list(sectors) or ["general"]

    def _get_source_type(self, source_id: str) -> str:
        for p in list(self._buffer):
            if p.source_id == source_id:
                return p.source_type
        return "unknown"

    def _get_source_sector(self, source_id: str) -> str:
        for p in list(self._buffer):
            if p.source_id == source_id:
                return p.tags.get("sector", "unknown")
        return "unknown"

    def _get_source_region(self, source_id: str) -> str:
        for p in list(self._buffer):
            if p.source_id == source_id:
                return p.tags.get("region", "unknown")
        return "unknown"


class SystemAnomalyDetector:
    def __init__(self, collector: TelemetryCollector):
        self.collector = collector
        self._patterns: Dict[str, List[Dict]] = defaultdict(list)
        self._correlation_cache: Dict[str, float] = {}

    def detect_cross_sector_correlation(self, window_minutes: int = 30) -> List[Dict]:
        anomalies = self.collector.get_anomalies(limit=500, min_severity=0.3, unresolved_only=True)
        sector_groups = defaultdict(list)
        for anomaly in anomalies:
            sector = anomaly.details.get("sector", "unknown")
            sector_groups[sector].append(anomaly)

        correlations = []
        sectors = list(sector_groups.keys())
        for i in range(len(sectors)):
            for j in range(i + 1, len(sectors)):
                s1, s2 = sectors[i], sectors[j]
                overlap = len(set(a.detected_at.hour for a in sector_groups[s1]) & set(a.detected_at.hour for a in sector_groups[s2]))
                if overlap > 3:
                    correlations.append({
                        "type": "cross_sector_correlation",
                        "sector_a": s1,
                        "sector_b": s2,
                        "correlation_score": overlap / max(len(sector_groups[s1]), len(sector_groups[s2])),
                        "timestamp": datetime.now(timezone.UTC).isoformat(),
                    })
        return correlations

    def detect_anomaly_pattern(self, anomaly_type: str, window_minutes: int = 60) -> Optional[Dict]:
        cutoff = datetime.now(timezone.UTC) - timedelta(minutes=window_minutes)
        recent = [a for a in self.collector._anomalies if a.anomaly_type == anomaly_type and a.detected_at > cutoff]

        if len(recent) >= 10:
            source_counts = defaultdict(int)
            for a in recent:
                source_counts[a.source_id] += 1
            most_frequent = max(source_counts, key=source_counts.get)
            return {
                "pattern_type": "recurring_anomaly",
                "anomaly_type": anomaly_type,
                "frequency": len(recent),
                "primary_source": most_frequent,
                "source_frequency": source_counts[most_frequent],
                "timespan_minutes": window_minutes,
                "recommendation": f"Investigate {most_frequent} for systemic issue",
            }
        return None


class HealthScoreAggregator:
    def __init__(self, collector: TelemetryCollector):
        self.collector = collector

    def compute_national_health_index(self) -> float:
        health_scores = self.collector.get_health_scores()
        if not health_scores:
            return 1.0
        weighted_sum = 0.0
        total_weight = 0.0

        weights = {
            "power": 0.20, "water": 0.15, "transportation": 0.15,
            "telecommunications": 0.10, "healthcare": 0.20,
            "emergency_services": 0.15, "government": 0.05,
        }

        for sector, score in health_scores.items():
            weight = weights.get(score.sector, 0.05)
            weighted_sum += score.overall_health * weight
            total_weight += weight

        return weighted_sum / total_weight if total_weight > 0 else 1.0

    def compute_sector_ranking(self) -> List[Dict]:
        scores = self.collector.get_health_scores()
        ranked = sorted(scores.values(), key=lambda s: s.overall_health)
        return [
            {
                "sector": s.sector,
                "health": s.overall_health,
                "resilience": s.resilience_score,
                "status": "healthy" if s.overall_health >= 0.9
                else "degraded" if s.overall_health >= 0.5
                else "critical",
            }
            for s in ranked
        ]
