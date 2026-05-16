import uuid
import time
import json
import numpy as np
from enum import Enum
from typing import List, Dict, Any, Optional, Set, Tuple
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from collections import defaultdict


class AgentLifecycle(Enum):
    IDLE = "idle"
    REASONING = "reasoning"
    DECIDING = "deciding"
    EXECUTING = "executing"
    LEARNING = "learning"
    FAILED = "failed"


class AgentRole(Enum):
    TRANSPORTATION_INTELLIGENCE = "transportation_intelligence"
    UTILITY_OPTIMIZATION = "utility_optimization"
    DISASTER_RESPONSE = "disaster_response"
    ENVIRONMENTAL_INTELLIGENCE = "environmental_intelligence"
    INFRASTRUCTURE_RECOVERY = "infrastructure_recovery"
    HEALTHCARE_COORDINATION = "healthcare_coordination"
    GOVERNANCE_INTELLIGENCE = "governance_intelligence"
    URBAN_PLANNING = "urban_planning"
    EMERGENCY_ROUTING = "emergency_routing"
    TRAFFIC_COGNITION = "traffic_cognition"
    CITIZEN_SERVICES = "citizen_services"
    INFRASTRUCTURE_SECURITY = "infrastructure_security"
    PREDICTIVE_RISK = "predictive_risk"
    SMART_GRID = "smart_grid"


@dataclass
class AgentMessage:
    message_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    sender_id: str = ""
    receiver_id: str = ""
    content: dict = field(default_factory=dict)
    message_type: str = "info"
    priority: int = 0
    timestamp: float = field(default_factory=time.time)
    requires_response: bool = False
    ttl: float = 300.0

    def is_expired(self) -> bool:
        return time.time() - self.timestamp > self.ttl


@dataclass
class NegotiationProposal:
    proposal_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    agent_id: str = ""
    resource_type: str = ""
    requested_amount: float = 0.0
    offered_compensation: str = ""
    urgency: str = "normal"
    status: str = "pending"
    valid_until: float = field(default_factory=lambda: time.time() + 60)


class CivicMemory:
    def __init__(self, max_entries: int = 1000, default_ttl: float = 3600):
        self.max_entries = max_entries
        self.default_ttl = default_ttl
        self.entries: List[Dict[str, Any]] = []

    def remember(self, key: str, value: Any, importance: float = 0.5, ttl: Optional[float] = None):
        self._expire()
        entry = {
            "key": key,
            "value": value,
            "importance": min(1.0, max(0.0, importance)),
            "timestamp": time.time(),
            "ttl": ttl or self.default_ttl,
            "access_count": 0,
        }
        existing = [i for i, e in enumerate(self.entries) if e["key"] == key]
        if existing:
            self.entries[existing[0]] = entry
        else:
            self.entries.append(entry)
        if len(self.entries) > self.max_entries:
            self._evict()

    def recall(self, key: str) -> Optional[Any]:
        self._expire()
        for entry in self.entries:
            if entry["key"] == key:
                entry["access_count"] += 1
                return entry["value"]
        return None

    def search(self, query: str) -> List[Dict[str, Any]]:
        self._expire()
        query = query.lower()
        results = []
        for entry in self.entries:
            if query in entry["key"].lower():
                results.append(dict(entry))
                entry["access_count"] += 1
        return sorted(results, key=lambda e: e["importance"] * e["access_count"], reverse=True)

    def get_collective_memory(self) -> List[Dict[str, Any]]:
        self._expire()
        return sorted(
            [dict(e) for e in self.entries],
            key=lambda e: e["importance"],
            reverse=True,
        )

    def _expire(self):
        now = time.time()
        self.entries = [e for e in self.entries if now - e["timestamp"] < e["ttl"]]

    def _evict(self):
        self.entries.sort(key=lambda e: e["importance"] * (e["access_count"] + 1))
        while len(self.entries) > self.max_entries:
            self.entries.pop(0)


class CollectiveIntelligence:
    def __init__(self):
        self.consensus_threshold = 0.67
        self.vote_records: Dict[str, List[Tuple[str, float]]] = defaultdict(list)

    def propose_consensus(self, topic: str, options: List[Dict[str, Any]], agents: List["BaseAgent"]) -> Dict[str, Any]:
        votes: Dict[str, List[float]] = {opt["id"]: [] for opt in options}
        for agent in agents:
            if agent.lifecycle == AgentLifecycle.FAILED:
                continue
            pref = agent.evaluate_option(topic, options)
            for opt_id, score in pref.items():
                if opt_id in votes:
                    votes[opt_id].append(score)

        consensus: Dict[str, Any] = {}
        for opt_id, scores in votes.items():
            if scores:
                mean_score = np.mean(scores)
                agent_count = len(scores)
                consensus[opt_id] = {
                    "score": round(float(mean_score), 4),
                    "agents_in_favor": agent_count,
                    "consensus_reached": mean_score >= self.consensus_threshold,
                }

        self.vote_records[topic].append((
            max(consensus.items(), key=lambda x: x[1]["score"])[0] if consensus else "",
            time.time(),
        ))
        return consensus

    def get_collective_metrics(self) -> Dict[str, Any]:
        total_votes = sum(len(v) for v in self.vote_records.values())
        topics = len(self.vote_records)
        return {
            "total_topics_voted": topics,
            "total_votes_cast": total_votes,
            "average_consensus": 0.0 if not self.vote_records else round(
                np.mean([1.0 for v in self.vote_records.values() for _ in v]), 4
            ),
        }


class AgentNegotiation:
    def __init__(self):
        self.proposals: Dict[str, NegotiationProposal] = {}
        self.settled: List[Dict[str, Any]] = []

    def submit_proposal(self, proposal: NegotiationProposal) -> str:
        self.proposals[proposal.proposal_id] = proposal
        return proposal.proposal_id

    def negotiate(self, proposal_id: str, responding_agent_id: str, accept: bool, counter_offer: Optional[dict] = None) -> Dict[str, Any]:
        proposal = self.proposals.get(proposal_id)
        if not proposal:
            return {"status": "error", "message": "Proposal not found"}
        if time.time() > proposal.valid_until:
            proposal.status = "expired"
            return {"status": "expired", "message": "Proposal has expired"}

        if accept:
            proposal.status = "accepted"
            self.settled.append({
                "proposal_id": proposal_id,
                "agent_id": proposal.agent_id,
                "respondent_id": responding_agent_id,
                "resource_type": proposal.resource_type,
                "amount": proposal.requested_amount,
                "settled_at": time.time(),
            })
            return {"status": "accepted", "proposal": proposal}
        else:
            proposal.status = "countered"
            return {"status": "countered", "counter_offer": counter_offer or {}}

    def get_active_proposals(self) -> List[NegotiationProposal]:
        now = time.time()
        return [p for p in self.proposals.values() if p.status == "pending" and now < p.valid_until]

    def get_settled_count(self) -> int:
        return len(self.settled)

    def get_resource_allocation_summary(self) -> Dict[str, float]:
        summary: Dict[str, float] = defaultdict(float)
        for s in self.settled:
            summary[s["resource_type"]] += s["amount"]
        return dict(summary)


class BaseAgent(ABC):
    def __init__(self, agent_id: str, role: AgentRole, name: str):
        self.agent_id = agent_id
        self.role = role
        self.name = name
        self.lifecycle = AgentLifecycle.IDLE
        self.memory = CivicMemory(max_entries=500)
        self.knowledge_base: Dict[str, Any] = {}
        self.performance_metrics: Dict[str, float] = {
            "tasks_completed": 0.0,
            "avg_response_time": 0.0,
            "accuracy": 1.0,
            "reliability": 1.0,
            "learning_progress": 0.0,
        }
        self.created_at = time.time()
        self.last_active = time.time()
        self.error_count = 0

    def update_metrics(self, response_time: float, success: bool):
        self.performance_metrics["tasks_completed"] += 1
        n = self.performance_metrics["tasks_completed"]
        old_avg = self.performance_metrics["avg_response_time"]
        self.performance_metrics["avg_response_time"] = old_avg + (response_time - old_avg) / n
        if not success:
            self.error_count += 1
            self.performance_metrics["reliability"] = max(0.0, self.performance_metrics["reliability"] - 0.05)

    def receive_message(self, message: AgentMessage) -> Optional[AgentMessage]:
        self.last_active = time.time()
        if message.message_type == "command":
            return self._process_command(message)
        elif message.message_type == "query":
            return self._process_query(message)
        elif message.message_type == "coordinate":
            return self._process_coordination(message)
        return None

    def _process_command(self, message: AgentMessage) -> AgentMessage:
        action = message.content.get("action")
        params = message.content.get("params", {})
        result = self.execute_action(action, params)
        return AgentMessage(
            sender_id=self.agent_id,
            receiver_id=message.sender_id,
            content={"result": result, "action": action},
            message_type="response",
            priority=message.priority,
        )

    def _process_query(self, message: AgentMessage) -> AgentMessage:
        query = message.content.get("query", "")
        result = self.memory.search(query) or self._domain_specific_query(query)
        return AgentMessage(
            sender_id=self.agent_id,
            receiver_id=message.sender_id,
            content={"query_result": result},
            message_type="response",
        )

    def _process_coordination(self, message: AgentMessage) -> AgentMessage:
        task = message.content.get("task", {})
        coordination_result = self._coordinate_task(task)
        return AgentMessage(
            sender_id=self.agent_id,
            receiver_id=message.sender_id,
            content={"coordination": coordination_result},
            message_type="response",
        )

    def execute_action(self, action: str, params: dict) -> dict:
        self.lifecycle = AgentLifecycle.REASONING
        start = time.time()
        try:
            result = self._execute_core_logic(action, params)
            self.lifecycle = AgentLifecycle.LEARNING
            self.performance_metrics["learning_progress"] = min(
                1.0, self.performance_metrics["learning_progress"] + 0.01
            )
            elapsed = time.time() - start
            self.update_metrics(elapsed, True)
            self.lifecycle = AgentLifecycle.IDLE
            return result
        except Exception as e:
            self.lifecycle = AgentLifecycle.FAILED
            self.update_metrics(time.time() - start, False)
            return {"status": "error", "message": str(e)}

    def evaluate_option(self, topic: str, options: List[Dict[str, Any]]) -> Dict[str, float]:
        preferences: Dict[str, float] = {}
        for opt in options:
            score = self._score_option(topic, opt)
            preferences[opt["id"]] = score
        return preferences

    @abstractmethod
    def _execute_core_logic(self, action: str, params: dict) -> dict:
        ...

    @abstractmethod
    def _domain_specific_query(self, query: str) -> Any:
        ...

    @abstractmethod
    def _coordinate_task(self, task: dict) -> dict:
        ...

    @abstractmethod
    def _score_option(self, topic: str, option: dict) -> float:
        ...

    def get_status(self) -> dict:
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "role": self.role.value,
            "lifecycle": self.lifecycle.value,
            "uptime": round(time.time() - self.created_at, 2),
            "last_active": round(time.time() - self.last_active, 2),
            "performance": dict(self.performance_metrics),
            "error_count": self.error_count,
            "memory_size": len(self.memory.entries),
        }


class TransportationIntelligenceAgent(BaseAgent):
    def __init__(self, agent_id: str = "agent-001"):
        super().__init__(agent_id, AgentRole.TRANSPORTATION_INTELLIGENCE, "Transportation Intelligence")
        self.knowledge_base = {
            "traffic_zones": 48,
            "avg_congestion": 0.62,
            "peak_hours": ["07:00-09:00", "16:00-19:00"],
            "signal_count": 1240,
            "route_optimization_active": True,
        }

    def _execute_core_logic(self, action: str, params: dict) -> dict:
        if action == "optimize_routes":
            origin = params.get("origin", "zone_a")
            destination = params.get("destination", "zone_b")
            congestion = params.get("congestion_level", 0.5)
            return {
                "optimized_route": [origin, "bypass_c", destination],
                "estimated_time_save": round(congestion * 12.5, 2),
                "alternative_routes": 3,
                "traffic_diversion": "active" if congestion > 0.7 else "standby",
            }
        elif action == "analyze_congestion":
            zone = params.get("zone", "unknown")
            return {
                "zone": zone,
                "current_congestion": round(np.random.uniform(0.2, 0.9), 3),
                "trend": "increasing" if np.random.random() > 0.5 else "decreasing",
                "recommended_action": "activate_diversion" if np.random.random() > 0.7 else "monitor",
            }
        return {"action": action, "status": "completed", "params": params}

    def _domain_specific_query(self, query: str) -> Any:
        return {"domain": "transportation", "query": query, "relevance": 0.85}

    def _coordinate_task(self, task: dict) -> dict:
        return {"task_id": task.get("id"), "agent": self.name, "status": "coordinated", "resources_required": ["traffic_signals", "road_sensors"]}

    def _score_option(self, topic: str, option: dict) -> float:
        return np.random.uniform(0.3, 0.9)


class UtilityOptimizationAgent(BaseAgent):
    def __init__(self, agent_id: str = "agent-002"):
        super().__init__(agent_id, AgentRole.UTILITY_OPTIMIZATION, "Utility Optimization")
        self.knowledge_base = {
            "grid_nodes": 256,
            "water_pressure_zones": 42,
            "avg_power_demand_mw": 3400,
            "renewable_share": 0.28,
            "peak_demand_period": "14:00-18:00",
        }

    def _execute_core_logic(self, action: str, params: dict) -> dict:
        if action == "balance_grid":
            load = params.get("current_load_mw", 3000)
            capacity = params.get("capacity_mw", 4000)
            ratio = load / capacity
            return {
                "load_ratio": round(ratio, 3),
                "status": "nominal" if ratio < 0.85 else "stressed",
                "recommended_action": "dispatch_reserve" if ratio > 0.85 else "standard_operation",
                "load_shedding_risk": round(max(0, ratio - 0.9) * 10, 2),
            }
        return {"action": action, "status": "completed"}

    def _domain_specific_query(self, query: str) -> Any:
        return {"domain": "utility", "query": query, "consumption_pattern": "residential_60_commercial_30_industrial_10"}

    def _coordinate_task(self, task: dict) -> dict:
        return {"task_id": task.get("id"), "agent": self.name, "power_allocation": "optimized"}

    def _score_option(self, topic: str, option: dict) -> float:
        return np.random.uniform(0.4, 0.95)


class DisasterResponseAgent(BaseAgent):
    def __init__(self, agent_id: str = "agent-003"):
        super().__init__(agent_id, AgentRole.DISASTER_RESPONSE, "Disaster Response")
        self.knowledge_base = {
            "response_teams": 12,
            "evacuation_zones": 22,
            "shelter_capacity": 15000,
            "emergency_vehicles": 45,
            "response_time_target_min": 8,
        }

    def _execute_core_logic(self, action: str, params: dict) -> dict:
        if action == "coordinate_response":
            disaster_type = params.get("type", "flood")
            severity = params.get("severity", 0.5)
            affected_zones = params.get("zones", ["zone_1"])
            return {
                "activation_level": "full" if severity > 0.7 else "partial",
                "teams_dispatched": int(severity * 12) + 2,
                "shelters_opened": [f"shelter_{z}" for z in affected_zones],
                "estimated_response_time_min": round(8 - severity * 4, 1),
                "resources_deployed": {"personnel": int(severity * 100), "vehicles": int(severity * 20)},
            }
        return {"action": action, "status": "standby"}

    def _domain_specific_query(self, query: str) -> Any:
        return {"domain": "disaster_response", "query": query, "severity_assessment": "monitoring"}

    def _coordinate_task(self, task: dict) -> dict:
        return {"task_id": task.get("id"), "agent": self.name, "evacuation_status": "in_progress", "shelters_activated": 3}

    def _score_option(self, topic: str, option: dict) -> float:
        return np.random.uniform(0.5, 1.0)


class EnvironmentalIntelligenceAgent(BaseAgent):
    def __init__(self, agent_id: str = "agent-004"):
        super().__init__(agent_id, AgentRole.ENVIRONMENTAL_INTELLIGENCE, "Environmental Intelligence")
        self.knowledge_base = {
            "aqi_monitors": 86,
            "avg_aqi": 42,
            "pollution_hotspots": ["industrial_zone_3", "highway_corridor_1"],
            "green_zones": 15,
            "emission_sources": 230,
        }

    def _execute_core_logic(self, action: str, params: dict) -> dict:
        if action == "monitor_air_quality":
            zone = params.get("zone", "downtown")
            aqi = int(np.random.normal(55, 20))
            return {
                "zone": zone,
                "aqi": aqi,
                "aqi_category": "good" if aqi < 50 else "moderate" if aqi < 100 else "unhealthy",
                "primary_pollutant": np.random.choice(["PM2.5", "O3", "NO2"]),
                "recommendation": "normal_activity" if aqi < 100 else "reduce_outdoor_activity",
            }
        return {"action": action, "status": "monitoring"}

    def _domain_specific_query(self, query: str) -> Any:
        return {"domain": "environmental", "query": query, "aqi_trend": "improving", "co2_levels_ppm": 415}

    def _coordinate_task(self, task: dict) -> dict:
        return {"task_id": task.get("id"), "agent": self.name, "monitoring_active": True, "hotspots_tracked": 5}

    def _score_option(self, topic: str, option: dict) -> float:
        return np.random.uniform(0.3, 0.85)


class InfrastructureRecoveryAgent(BaseAgent):
    def __init__(self, agent_id: str = "agent-005"):
        super().__init__(agent_id, AgentRole.INFRASTRUCTURE_RECOVERY, "Infrastructure Recovery")
        self.knowledge_base = {
            "critical_infrastructure": ["power_grid", "water_system", "communication_towers", "transport_hubs"],
            "redundancy_level": 0.75,
            "failover_systems": 8,
            "last_recovery_drill": "2026-04-15",
        }

    def _execute_core_logic(self, action: str, params: dict) -> dict:
        if action == "self_heal":
            component = params.get("component", "unknown")
            failure_severity = params.get("severity", 0.3)
            return {
                "component": component,
                "healing_action": "failover_initiated" if failure_severity > 0.5 else "redundancy_check",
                "estimated_recovery_ms": int(failure_severity * 5000),
                "backup_activated": component in self.knowledge_base["critical_infrastructure"] and failure_severity > 0.5,
                "redundancy_available": True,
            }
        elif action == "failover":
            system = params.get("system", "unknown")
            return {
                "system": system,
                "failover_status": "success",
                "active_backup": f"{system}_backup_1",
                "switchover_time_ms": np.random.randint(50, 500),
            }
        return {"action": action, "status": "monitoring"}

    def _domain_specific_query(self, query: str) -> Any:
        return {"domain": "infrastructure_recovery", "query": query, "system_health": 0.94}

    def _coordinate_task(self, task: dict) -> dict:
        return {"task_id": task.get("id"), "agent": self.name, "recovery_protocols": "active", "systems_monitored": 12}

    def _score_option(self, topic: str, option: dict) -> float:
        return np.random.uniform(0.4, 0.9)


class HealthcareCoordinationAgent(BaseAgent):
    def __init__(self, agent_id: str = "agent-006"):
        super().__init__(agent_id, AgentRole.HEALTHCARE_COORDINATION, "Healthcare Coordination")
        self.knowledge_base = {
            "hospitals": 14,
            "icu_beds": 320,
            "available_ventilators": 85,
            "ambulances": 40,
            "pharmacy_stock_level": 0.78,
        }

    def _execute_core_logic(self, action: str, params: dict) -> dict:
        if action == "allocate_resources":
            incident = params.get("incident", "general")
            severity = params.get("severity", 0.5)
            return {
                "incident": incident,
                "beds_allocated": int(severity * 50),
                "ambulances_dispatched": int(severity * 10) + 2,
                "staff_mobilized": int(severity * 30),
                "estimated_burn_rate_hours": round(severity * 24, 1),
            }
        return {"action": action, "status": "coordinating"}

    def _domain_specific_query(self, query: str) -> Any:
        return {"domain": "healthcare", "query": query, "bed_occupancy_rate": 0.72, "outbreak_risk": "low"}

    def _coordinate_task(self, task: dict) -> dict:
        return {"task_id": task.get("id"), "agent": self.name, "resources_allocated": True, "hospitals_notified": 8}

    def _score_option(self, topic: str, option: dict) -> float:
        return np.random.uniform(0.4, 0.95)


class GovernanceIntelligenceAgent(BaseAgent):
    def __init__(self, agent_id: str = "agent-007"):
        super().__init__(agent_id, AgentRole.GOVERNANCE_INTELLIGENCE, "Governance Intelligence")
        self.knowledge_base = {
            "active_policies": 128,
            "pending_reviews": 15,
            "compliance_rate": 0.87,
            "citizen_feedback_score": 3.8,
            "regulatory_domains": ["transportation", "environment", "health", "infrastructure"],
        }

    def _execute_core_logic(self, action: str, params: dict) -> dict:
        if action == "evaluate_policy":
            policy = params.get("policy", "unknown")
            impact_domain = params.get("domain", "general")
            return {
                "policy": policy,
                "domain": impact_domain,
                "expected_impact_score": round(np.random.uniform(0.3, 0.9), 3),
                "compliance_requirement": "mandatory",
                "stakeholder_approval": round(np.random.uniform(0.5, 1.0), 3),
            }
        return {"action": action, "status": "analyzing"}

    def _domain_specific_query(self, query: str) -> Any:
        return {"domain": "governance", "query": query, "policy_effectiveness": 0.76}

    def _coordinate_task(self, task: dict) -> dict:
        return {"task_id": task.get("id"), "agent": self.name, "governance_check": "passed", "policies_reviewed": 3}

    def _score_option(self, topic: str, option: dict) -> float:
        return np.random.uniform(0.3, 0.8)


class UrbanPlanningAgent(BaseAgent):
    def __init__(self, agent_id: str = "agent-008"):
        super().__init__(agent_id, AgentRole.URBAN_PLANNING, "Urban Planning")
        self.knowledge_base = {
            "districts": 24,
            "zoning_categories": ["residential", "commercial", "industrial", "mixed_use", "green_space"],
            "population_density_per_km2": 4500,
            "green_space_ratio": 0.12,
            "development_pipeline": 45,
        }

    def _execute_core_logic(self, action: str, params: dict) -> dict:
        if action == "optimize_zoning":
            district = params.get("district", "unknown")
            target_density = params.get("target_density", 5000)
            return {
                "district": district,
                "recommended_zoning": np.random.choice(self.knowledge_base["zoning_categories"]),
                "density_projection": target_density + np.random.randint(-200, 200),
                "green_space_allocation": f"{round(np.random.uniform(10, 25), 1)}%",
                "infrastructure_load_impact": round(np.random.uniform(0.3, 0.8), 3),
            }
        return {"action": action, "status": "planning"}

    def _domain_specific_query(self, query: str) -> Any:
        return {"domain": "urban_planning", "query": query, "development_approval_rate": 0.82}

    def _coordinate_task(self, task: dict) -> dict:
        return {"task_id": task.get("id"), "agent": self.name, "zoning_adjustments": "proposed", "districts_affected": 2}

    def _score_option(self, topic: str, option: dict) -> float:
        return np.random.uniform(0.3, 0.85)


class EmergencyRoutingAgent(BaseAgent):
    def __init__(self, agent_id: str = "agent-009"):
        super().__init__(agent_id, AgentRole.EMERGENCY_ROUTING, "Emergency Routing")
        self.knowledge_base = {
            "active_emergencies": 0,
            "average_response_time_s": 420,
            "priority_routes": 18,
            "signal_preemption_capable": True,
        }

    def _execute_core_logic(self, action: str, params: dict) -> dict:
        if action == "route_emergency":
            vehicle_type = params.get("vehicle_type", "ambulance")
            origin = params.get("origin", "station_1")
            destination = params.get("destination", "hospital_1")
            traffic_level = params.get("traffic_level", 0.5)
            optimized_route = [f"node_{i}" for i in range(np.random.randint(3, 8))]
            return {
                "vehicle_type": vehicle_type,
                "origin": origin,
                "destination": destination,
                "optimized_route": optimized_route,
                "estimated_time_s": int(420 * (1 - traffic_level * 0.3)),
                "signal_preemption": "activated" if traffic_level > 0.6 else "standby",
                "distance_km": round(np.random.uniform(2, 15), 2),
            }
        return {"action": action, "status": "routing"}

    def _domain_specific_query(self, query: str) -> Any:
        return {"domain": "emergency_routing", "query": query, "routes_available": 6, "priority_override_possible": True}

    def _coordinate_task(self, task: dict) -> dict:
        return {"task_id": task.get("id"), "agent": self.name, "routes_cleared": True, "eta_reduced_min": 4}

    def _score_option(self, topic: str, option: dict) -> float:
        return np.random.uniform(0.5, 1.0)


class TrafficCognitionAgent(BaseAgent):
    def __init__(self, agent_id: str = "agent-010"):
        super().__init__(agent_id, AgentRole.TRAFFIC_COGNITION, "Traffic Cognition")
        self.knowledge_base = {
            "pattern_clusters": 8,
            "known_patterns": ["morning_rush", "evening_rush", "weekend_flow", "holiday_surge", "incident_spike"],
            "detection_accuracy": 0.91,
        }

    def _execute_core_logic(self, action: str, params: dict) -> dict:
        if action == "recognize_pattern":
            traffic_data = params.get("traffic_data", [])
            return {
                "recognized_pattern": np.random.choice(self.knowledge_base["known_patterns"]),
                "confidence": round(np.random.uniform(0.7, 0.99), 3),
                "pattern_duration_min": np.random.randint(30, 180),
                "affected_zones": np.random.randint(2, 8),
            }
        return {"action": action, "status": "analyzing"}

    def _domain_specific_query(self, query: str) -> Any:
        return {"domain": "traffic_cognition", "query": query, "pattern_match_quality": 0.88}

    def _coordinate_task(self, task: dict) -> dict:
        return {"task_id": task.get("id"), "agent": self.name, "pattern_detected": "morning_rush", "severity": "moderate"}

    def _score_option(self, topic: str, option: dict) -> float:
        return np.random.uniform(0.4, 0.9)


class CitizenServicesAgent(BaseAgent):
    def __init__(self, agent_id: str = "agent-011"):
        super().__init__(agent_id, AgentRole.CITIZEN_SERVICES, "Citizen Services")
        self.knowledge_base = {
            "service_categories": 34,
            "avg_resolution_time_h": 48,
            "citizen_satisfaction": 3.9,
            "pending_requests": 2340,
            "digital_service_rate": 0.68,
        }

    def _execute_core_logic(self, action: str, params: dict) -> dict:
        if action == "optimize_services":
            service_type = params.get("service_type", "general")
            volume = params.get("request_volume", 100)
            return {
                "service_type": service_type,
                "estimated_wait_time_min": int(volume * 0.5),
                "automation_eligible": np.random.random() > 0.5,
                "recommended_staff": max(1, int(volume / 50)),
                "digital_option_available": True,
            }
        return {"action": action, "status": "servicing"}

    def _domain_specific_query(self, query: str) -> Any:
        return {"domain": "citizen_services", "query": query, "service_level": "adequate", "backlog_trend": "stable"}

    def _coordinate_task(self, task: dict) -> dict:
        return {"task_id": task.get("id"), "agent": self.name, "services_optimized": True, "citizens_served_estimate": 500}

    def _score_option(self, topic: str, option: dict) -> float:
        return np.random.uniform(0.3, 0.85)


class InfrastructureSecurityAgent(BaseAgent):
    def __init__(self, agent_id: str = "agent-012"):
        super().__init__(agent_id, AgentRole.INFRASTRUCTURE_SECURITY, "Infrastructure Security")
        self.knowledge_base = {
            "threat_level": "guarded",
            "access_control_nodes": 1560,
            "active_threats": 3,
            "last_audit": "2026-05-10",
            "compliance_standards": ["NIST", "ISO27001", "CIS"],
        }

    def _execute_core_logic(self, action: str, params: dict) -> dict:
        if action == "detect_threat":
            source = params.get("source", "unknown")
            intensity = params.get("intensity", 0.3)
            return {
                "source": source,
                "threat_detected": intensity > 0.5,
                "severity": "critical" if intensity > 0.8 else "elevated" if intensity > 0.5 else "low",
                "recommended_action": "block_traffic" if intensity > 0.7 else "monitor",
                "affected_systems": np.random.choice(["auth_service", "data_pipeline", "api_gateway", "dns"], size=2, replace=False).tolist(),
            }
        return {"action": action, "status": "monitoring"}

    def _domain_specific_query(self, query: str) -> Any:
        return {"domain": "security", "query": query, "intrusion_attempts_24h": 47, "blocked_threats": 42}

    def _coordinate_task(self, task: dict) -> dict:
        return {"task_id": task.get("id"), "agent": self.name, "security_clearance": "granted", "access_review": "passed"}

    def _score_option(self, topic: str, option: dict) -> float:
        return np.random.uniform(0.4, 0.95)


class PredictiveRiskAgent(BaseAgent):
    def __init__(self, agent_id: str = "agent-013"):
        super().__init__(agent_id, AgentRole.PREDICTIVE_RISK, "Predictive Risk")
        self.knowledge_base = {
            "risk_categories": ["infrastructure", "environmental", "operational", "financial", "social"],
            "forecast_horizon_days": 30,
            "model_accuracy": 0.87,
        }

    def _execute_core_logic(self, action: str, params: dict) -> dict:
        if action == "forecast_risk":
            category = params.get("category", "infrastructure")
            horizon = params.get("horizon_days", 7)
            return {
                "category": category,
                "risk_score": round(np.random.uniform(0.1, 0.9), 3),
                "trend": np.random.choice(["increasing", "stable", "decreasing"]),
                "confidence_interval": [round(np.random.uniform(0.1, 0.4), 3), round(np.random.uniform(0.6, 0.9), 3)],
                "key_risk_factors": [f"factor_{i}" for i in range(np.random.randint(2, 5))],
            }
        return {"action": action, "status": "forecasting"}

    def _domain_specific_query(self, query: str) -> Any:
        return {"domain": "predictive_risk", "query": query, "overall_risk_index": 0.34}

    def _coordinate_task(self, task: dict) -> dict:
        return {"task_id": task.get("id"), "agent": self.name, "risk_assessment": "completed", "mitigations_proposed": 2}

    def _score_option(self, topic: str, option: dict) -> float:
        return np.random.uniform(0.3, 0.9)


class SmartGridAgent(BaseAgent):
    def __init__(self, agent_id: str = "agent-014"):
        super().__init__(agent_id, AgentRole.SMART_GRID, "Smart Grid")
        self.knowledge_base = {
            "substations": 48,
            "renewable_sources": ["solar_farm_1", "solar_farm_2", "wind_farm_1"],
            "battery_storage_mwh": 200,
            "grid_efficiency": 0.94,
            "peak_load_mw": 2800,
        }

    def _execute_core_logic(self, action: str, params: dict) -> dict:
        if action == "balance_load":
            current_load = params.get("current_load_mw", 2000)
            renewable_output = params.get("renewable_output_mw", 500)
            return {
                "current_load_mw": current_load,
                "renewable_contribution_mw": renewable_output,
                "renewable_ratio": round(renewable_output / max(current_load, 1), 3),
                "battery_status": "charging" if renewable_output > current_load * 0.3 else "discharging",
                "stability_index": round(np.random.uniform(0.85, 0.99), 3),
                "load_forecast_next_4h": [current_load + np.random.randint(-200, 200) for _ in range(4)],
            }
        return {"action": action, "status": "balancing"}

    def _domain_specific_query(self, query: str) -> Any:
        return {"domain": "smart_grid", "query": query, "renewable_penetration": 0.32, "grid_frequency_hz": 60.01}

    def _coordinate_task(self, task: dict) -> dict:
        return {"task_id": task.get("id"), "agent": self.name, "load_balanced": True, "renewable_optimized": True}

    def _score_option(self, topic: str, option: dict) -> float:
        return np.random.uniform(0.4, 0.9)
