import os
import time
import uuid
from typing import Optional, Dict, Any

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor, ConsoleSpanExporter
from opentelemetry.sdk.resources import Resource, SERVICE_NAME, SERVICE_VERSION, DEPLOYMENT_ENVIRONMENT
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

from fastapi import FastAPI, Request


def setup_tracing(
    app: FastAPI,
    service_name: str,
    service_version: str = "1.0.0",
    environment: str = "production",
    otlp_endpoint: Optional[str] = None,
    sample_rate: float = 1.0,
    batch_export_interval_ms: int = 5000,
    batch_export_max_queue_size: int = 2048,
    batch_export_max_export_batch_size: int = 512,
) -> TracerProvider:
    civic_resource = Resource.create({
        SERVICE_NAME: service_name,
        SERVICE_VERSION: service_version,
        DEPLOYMENT_ENVIRONMENT: environment,
        "civic.platform": "singularity",
        "civic.sector": os.getenv("CIVIC_SECTOR", "general"),
        "civic.region": os.getenv("CIVIC_REGION", "unknown"),
        "civic.node_id": os.getenv("CIVIC_NODE_ID", str(uuid.uuid4())),
        "civic.data_classification": os.getenv("CIVIC_DATA_CLASSIFICATION", "internal"),
    })

    provider = TracerProvider(
        resource=civic_resource,
        sampler=trace.sampling.ParentBased(
            root=trace.sampling.TraceIdRatioBased(sample_rate)
        ),
    )

    if otlp_endpoint:
        otlp_exporter = OTLPSpanExporter(
            endpoint=otlp_endpoint,
            insecure=os.getenv("OTLP_INSECURE", "false").lower() == "true",
            headers={
                "x-civic-service": service_name,
                "x-civic-environment": environment,
            },
        )
        provider.add_span_processor(
            BatchSpanProcessor(
                otlp_exporter,
                max_queue_size=batch_export_max_queue_size,
                max_export_batch_size=batch_export_max_export_batch_size,
                schedule_delay_millis=batch_export_interval_ms,
            )
        )

    if os.getenv("TRACE_CONSOLE", "false").lower() == "true":
        provider.add_span_processor(BatchSpanProcessor(ConsoleSpanExporter()))

    trace.set_tracer_provider(provider)

    FastAPIInstrumentor.instrument_app(
        app,
        tracer_provider=provider,
        excluded_urls="health,metrics,readyz,",  # Exclude health check endpoints
        request_hook=_request_hook,
        response_hook=_response_hook,
    )

    return provider


def _request_hook(span: trace.Span, request: Request) -> None:
    span.set_attribute("civic.request_id", str(uuid.uuid4()))
    span.set_attribute("civic.client_ip", request.client.host if request.client else "unknown")
    span.set_attribute("civic.user_agent", request.headers.get("user-agent", ""))
    span.set_attribute("civic.auth_scope", request.headers.get("x-civic-scope", "anonymous"))
    span.set_attribute("civic.session_id", request.headers.get("x-session-id", ""))

    if "x-civic-sector" in request.headers:
        span.set_attribute("civic.sector", request.headers["x-civic-sector"])
    if "x-civic-region" in request.headers:
        span.set_attribute("civic.region", request.headers["x-civic-region"])
    if "x-civic-jurisdiction" in request.headers:
        span.set_attribute("civic.jurisdiction", request.headers["x-civic-jurisdiction"])

    span.set_attribute("civic.trace_type", "api_request")


def _response_hook(span: trace.Span, request: Request, response) -> None:
    span.set_attribute("civic.status_code", response.status_code)
    span.set_attribute("civic.response_size", response.headers.get("content-length", 0))


def get_tracer(service_name: str) -> trace.Tracer:
    return trace.get_tracer(service_name)


class CivicSpanContext:
    def __init__(self, tracer: trace.Tracer, span_name: str, attributes: Optional[Dict[str, Any]] = None):
        self.tracer = tracer
        self.span_name = span_name
        self.attributes = attributes or {}

    def __enter__(self):
        self.span = self.tracer.start_span(self.span_name)
        self.token = trace.set_span_in_context(self.span)
        for key, value in self.attributes.items():
            self.span.set_attribute(key, value)
        self.span.set_attribute("civic.span_started_at", time.time_ns())
        return self.span

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self.span.record_exception(exc_val)
            self.span.set_status(trace.Status(trace.StatusCode.ERROR, str(exc_val)))
        self.span.set_attribute("civic.span_duration_ns", time.time_ns() - self.span.start_time)
        self.span.end()
        trace.detach(self.token)


def trace_decision(
    tracer: trace.Tracer,
    agent_id: str,
    decision_type: str,
    confidence: float,
    risk_score: float,
    metadata: Optional[Dict[str, Any]] = None,
) -> None:
    with tracer.start_as_current_span(f"agent.decision.{decision_type}") as span:
        span.set_attribute("civic.agent_id", agent_id)
        span.set_attribute("civic.decision_type", decision_type)
        span.set_attribute("civic.decision_confidence", confidence)
        span.set_attribute("civic.decision_risk_score", risk_score)
        span.set_attribute("civic.decision_timestamp", time.time_ns())
        span.set_attribute("civic.trace_type", "agent_decision")

        if metadata:
            for key, value in metadata.items():
                span.set_attribute(f"civic.decision.{key}", value)


def trace_anomaly(
    tracer: trace.Tracer,
    source_id: str,
    anomaly_type: str,
    severity: float,
    details: Dict[str, Any],
) -> None:
    with tracer.start_as_current_span(f"anomaly.{anomaly_type}") as span:
        span.set_attribute("civic.source_id", source_id)
        span.set_attribute("civic.anomaly_type", anomaly_type)
        span.set_attribute("civic.anomaly_severity", severity)
        span.set_attribute("civic.trace_type", "anomaly")
        span.set_status(trace.Status(trace.StatusCode.ERROR if severity > 0.7 else trace.StatusCode.OK))

        for key, value in details.items():
            span.set_attribute(f"civic.anomaly.{key}", value)


def trace_emergency(
    tracer: trace.Tracer,
    emergency_id: str,
    emergency_type: str,
    severity_level: int,
    affected_sectors: list,
) -> None:
    with tracer.start_as_current_span(f"emergency.{emergency_type}") as span:
        span.set_attribute("civic.emergency_id", emergency_id)
        span.set_attribute("civic.emergency_type", emergency_type)
        span.set_attribute("civic.emergency_severity", severity_level)
        span.set_attribute("civic.affected_sectors", ",".join(affected_sectors))
        span.set_attribute("civic.trace_type", "emergency")
        span.set_status(trace.Status(trace.StatusCode.ERROR))


def propagate_trace_context(headers: Dict[str, str]) -> Dict[str, str]:
    ctx = trace.get_current_span().get_span_context() if trace.get_current_span() else None
    if ctx and ctx.is_valid:
        headers["traceparent"] = f"00-{ctx.trace_id:032x}-{ctx.span_id:016x}-{'01' if ctx.trace_flags else '00'}"
        headers["tracestate"] = f"civic=platform:singularity"
    return headers
