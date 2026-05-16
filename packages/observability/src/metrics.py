import os
import time
import uuid
from typing import Dict, List, Optional, Callable
from enum import Enum
from dataclasses import dataclass, field

from prometheus_client import (
    Counter,
    Gauge,
    Histogram,
    Summary,
    Info,
    Enum as PromEnum,
    generate_latest,
    REGISTRY,
    CollectorRegistry,
    push_to_gateway,
)


class CivicMetricsRegistry:
    def __init__(self, service_name: str, registry: Optional[CollectorRegistry] = None):
        self.service_name = service_name
        self.registry = registry or REGISTRY
        self._metrics: Dict[str, object] = {}
        self._initialize_default_metrics()

    def _initialize_default_metrics(self):
        self._metrics["info"] = Info(
            name="civic_service_info",
            documentation="CIVIC-AI Singularity service metadata",
            registry=self.registry,
        )
        self._metrics["info"].info({
            "service": self.service_name,
            "platform": "singularity",
            "version": "1.0.0",
        })

    @property
    def infrastructure_health(self) -> Gauge:
        key = "infrastructure_health"
        if key not in self._metrics:
            self._metrics[key] = Gauge(
                name="civic_infrastructure_health",
                documentation="Infrastructure health score by sector (0.0 = failed, 1.0 = healthy)",
                labelnames=["sector", "node_id", "node_type", "region"],
                registry=self.registry,
            )
        return self._metrics[key]

    @property
    def service_uptime(self) -> Counter:
        key = "service_uptime"
        if key not in self._metrics:
            self._metrics[key] = Counter(
                name="civic_service_uptime_seconds_total",
                documentation="Total uptime in seconds for each service",
                labelnames=["service_name", "service_version", "deployment_environment", "region"],
                registry=self.registry,
            )
        return self._metrics[key]

    @property
    def alert_severity(self) -> Histogram:
        key = "alert_severity"
        if key not in self._metrics:
            self._metrics[key] = Histogram(
                name="civic_alert_severity",
                documentation="Distribution of alert severity levels",
                labelnames=["alert_type", "sector", "region", "source"],
                buckets=[0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0],
                registry=self.registry,
            )
        return self._metrics[key]

    @property
    def agent_decisions(self) -> Counter:
        key = "agent_decisions"
        if key not in self._metrics:
            self._metrics[key] = Counter(
                name="civic_agent_decisions_total",
                documentation="Total count of AI agent decisions by type and outcome",
                labelnames=["agent_id", "agent_role", "decision_type", "outcome", "sector", "confidence_bucket"],
                registry=self.registry,
            )
        return self._metrics[key]

    @property
    def telemetry_ingestion_rate(self) -> Counter:
        key = "telemetry_ingestion"
        if key not in self._metrics:
            self._metrics[key] = Counter(
                name="civic_telemetry_ingested_total",
                documentation="Total telemetry data points ingested",
                labelnames=["source_type", "source_id", "metric_name", "data_classification", "region"],
                registry=self.registry,
            )
        return self._metrics[key]

    @property
    def api_request_duration(self) -> Histogram:
        key = "api_request_duration"
        if key not in self._metrics:
            self._metrics[key] = Histogram(
                name="civic_api_request_duration_seconds",
                documentation="API request duration in seconds",
                labelnames=["method", "endpoint", "status_code", "service", "sector", "auth_scope"],
                buckets=[0.001, 0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0],
                registry=self.registry,
            )
        return self._metrics[key]

    @property
    def anomaly_detection_rate(self) -> Counter:
        key = "anomaly_rate"
        if key not in self._metrics:
            self._metrics[key] = Counter(
                name="civic_anomalies_detected_total",
                documentation="Total count of detected anomalies by type and severity",
                labelnames=["anomaly_type", "source_type", "severity_bucket", "sector", "region", "detection_method"],
                registry=self.registry,
            )
        return self._metrics[key]

    @property
    def societal_health(self) -> Gauge:
        key = "societal_health"
        if key not in self._metrics:
            self._metrics[key] = Gauge(
                name="civic_societal_health_score",
                documentation="Composite societal health score by sector and dimension",
                labelnames=["sector", "dimension", "region", "calculation_method"],
                registry=self.registry,
            )
        return self._metrics[key]

    @property
    def active_connections(self) -> Gauge:
        key = "active_connections"
        if key not in self._metrics:
            self._metrics[key] = Gauge(
                name="civic_active_connections",
                documentation="Number of active connections by type",
                labelnames=["connection_type", "service", "sector", "protocol"],
                registry=self.registry,
            )
        return self._metrics[key]

    @property
    def resource_utilization(self) -> Gauge:
        key = "resource_utilization"
        if key not in self._metrics:
            self._metrics[key] = Gauge(
                name="civic_resource_utilization",
                documentation="Resource utilization ratio (0.0 to 1.0)",
                labelnames=["resource_type", "sector", "node_id", "unit"],
                registry=self.registry,
            )
        return self._metrics[key]

    @property
    def emergency_events(self) -> Counter:
        key = "emergency_events"
        if key not in self._metrics:
            self._metrics[key] = Counter(
                name="civic_emergency_events_total",
                documentation="Total count of emergency events by type and level",
                labelnames=["emergency_type", "severity_level", "sector", "region", "status"],
                registry=self.registry,
            )
        return self._metrics[key]

    @property
    def policy_evaluation(self) -> Counter:
        key = "policy_eval"
        if key not in self._metrics:
            self._metrics[key] = Counter(
                name="civic_policy_evaluations_total",
                documentation="Total count of OPA policy evaluations by result",
                labelnames=["policy_name", "decision", "sector", "evaluation_time_ms_bucket"],
                registry=self.registry,
            )
        return self._metrics[key]

    @property
    def data_flow_volume(self) -> Counter:
        key = "data_flow"
        if key not in self._metrics:
            self._metrics[key] = Counter(
                name="civic_data_flow_bytes_total",
                documentation="Total data volume transferred between services",
                labelnames=["source_service", "target_service", "data_type", "sector", "protocol"],
                registry=self.registry,
            )
        return self._metrics[key]

    @property
    def agent_latency(self) -> Summary:
        key = "agent_latency"
        if key not in self._metrics:
            self._metrics[key] = Summary(
                name="civic_agent_decision_latency_seconds",
                documentation="Latency of agent decision-making in seconds",
                labelnames=["agent_id", "decision_type", "model_version"],
                registry=self.registry,
            )
        return self._metrics[key]

    @property
    def digital_twin_sync(self) -> Gauge:
        key = "twin_sync"
        if key not in self._metrics:
            self._metrics[key] = Gauge(
                name="civic_digital_twin_sync_lag_seconds",
                documentation="Digital twin synchronization lag in seconds",
                labelnames=["entity_type", "entity_id", "sector", "region"],
                registry=self.registry,
            )
        return self._metrics[key]

    @property
    def queue_depth(self) -> Gauge:
        key = "queue_depth"
        if key not in self._metrics:
            self._metrics[key] = Gauge(
                name="civic_queue_depth",
                documentation="Current message queue depth by queue name",
                labelnames=["queue_name", "queue_type", "sector", "priority"],
                registry=self.registry,
            )
        return self._metrics[key]

    @property
    def encryption_operations(self) -> Counter:
        key = "encryption_ops"
        if key not in self._metrics:
            self._metrics[key] = Counter(
                name="civic_encryption_operations_total",
                documentation="Total count of encryption operations by type",
                labelnames=["operation", "algorithm", "key_type", "outcome"],
                registry=self.registry,
            )
        return self._metrics[key]

    def record_infrastructure_health(self, sector: str, node_id: str, node_type: str, region: str, health: float):
        self.infrastructure_health.labels(sector=sector, node_id=node_id, node_type=node_type, region=region).set(health)

    def record_service_uptime(self, service_name: str, version: str, environment: str, region: str, seconds: float):
        self.service_uptime.labels(
            service_name=service_name, service_version=version,
            deployment_environment=environment, region=region
        ).inc(seconds)

    def record_alert(self, alert_type: str, sector: str, region: str, source: str, severity: float):
        self.alert_severity.labels(alert_type=alert_type, sector=sector, region=region, source=source).observe(severity)

    def record_agent_decision(self, agent_id: str, agent_role: str, decision_type: str, outcome: str, sector: str, confidence: float):
        confidence_bucket = self._bucket_confidence(confidence)
        self.agent_decisions.labels(
            agent_id=agent_id, agent_role=agent_role, decision_type=decision_type,
            outcome=outcome, sector=sector, confidence_bucket=confidence_bucket
        ).inc()

    def record_telemetry_ingestion(self, source_type: str, source_id: str, metric_name: str, classification: str, region: str):
        self.telemetry_ingestion_rate.labels(
            source_type=source_type, source_id=source_id,
            metric_name=metric_name, data_classification=classification, region=region
        ).inc()

    def record_api_request(self, method: str, endpoint: str, status_code: int, service: str, sector: str, auth_scope: str, duration: float):
        self.api_request_duration.labels(
            method=method, endpoint=endpoint, status_code=status_code,
            service=service, sector=sector, auth_scope=auth_scope
        ).observe(duration)

    def record_anomaly(self, anomaly_type: str, source_type: str, severity: float, sector: str, region: str, method: str):
        severity_bucket = self._bucket_severity(severity)
        self.anomaly_detection_rate.labels(
            anomaly_type=anomaly_type, source_type=source_type,
            severity_bucket=severity_bucket, sector=sector, region=region, detection_method=method
        ).inc()

    def record_societal_health(self, sector: str, dimension: str, region: str, method: str, score: float):
        self.societal_health.labels(sector=sector, dimension=dimension, region=region, calculation_method=method).set(score)

    def push_metrics(self, gateway_url: str, job_name: str, grouping_key: Optional[Dict[str, str]] = None):
        push_to_gateway(
            gateway=gateway_url,
            job=job_name,
            registry=self.registry,
            grouping_key=grouping_key or {"service": self.service_name},
        )

    def generate_latest(self) -> bytes:
        return generate_latest(self.registry)

    @staticmethod
    def _bucket_confidence(confidence: float) -> str:
        if confidence >= 0.95:
            return "0.95-1.0"
        elif confidence >= 0.85:
            return "0.85-0.95"
        elif confidence >= 0.70:
            return "0.70-0.85"
        elif confidence >= 0.50:
            return "0.50-0.70"
        else:
            return "0.0-0.50"

    @staticmethod
    def _bucket_severity(severity: float) -> str:
        if severity >= 0.9:
            return "critical"
        elif severity >= 0.7:
            return "high"
        elif severity >= 0.4:
            return "medium"
        else:
            return "low"
