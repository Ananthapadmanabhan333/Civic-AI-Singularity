import uuid
import time
import json
from typing import List, Dict, Any, Optional, Callable
from collections import defaultdict, deque
from enum import Enum

from .agent_framework import (
    BaseAgent,
    AgentMessage,
    CivicMemory,
    CollectiveIntelligence,
    AgentNegotiation,
    AgentLifecycle,
    AgentRole,
    TransportationIntelligenceAgent,
    UtilityOptimizationAgent,
    DisasterResponseAgent,
    EnvironmentalIntelligenceAgent,
    InfrastructureRecoveryAgent,
    HealthcareCoordinationAgent,
    GovernanceIntelligenceAgent,
    UrbanPlanningAgent,
    EmergencyRoutingAgent,
    TrafficCognitionAgent,
    CitizenServicesAgent,
    InfrastructureSecurityAgent,
    PredictiveRiskAgent,
    SmartGridAgent,
)


class TaskStatus(Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    VALIDATING = "validating"
    COMPLETED = "completed"
    FAILED = "failed"
    ROLLED_BACK = "rolled_back"


class OrchestrationPhase(Enum):
    IDLE = "idle"
    TASK_DECOMPOSITION = "task_decomposition"
    AGENT_SELECTION = "agent_selection"
    EXECUTION = "execution"
    CONSENSUS_BUILDING = "consensus_building"
    VALIDATION = "validation"
    COMPLETED = "completed"


@dataclass
class OrchestrationTask:
    task_id: str
    description: str
    required_roles: List[AgentRole]
    priority: int
    dependencies: List[str]
    status: TaskStatus
    result: Optional[dict] = None
    assigned_agents: List[str] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)
    completed_at: Optional[float] = None

    def duration(self) -> float:
        if self.completed_at:
            return self.completed_at - self.created_at
        return time.time() - self.created_at


class DAGExecutor:
    def __init__(self):
        self.tasks: Dict[str, OrchestrationTask] = {}
        self.graph: Dict[str, List[str]] = defaultdict(list)
        self.reverse_graph: Dict[str, List[str]] = defaultdict(list)

    def add_task(self, task: OrchestrationTask, dependencies: List[str] = None):
        self.tasks[task.task_id] = task
        for dep_id in (dependencies or []):
            self.graph[dep_id].append(task.task_id)
            self.reverse_graph[task.task_id].append(dep_id)

    def get_execution_order(self) -> List[str]:
        in_degree: Dict[str, int] = {}
        for tid in self.tasks:
            in_degree[tid] = len(self.reverse_graph.get(tid, []))
        queue = deque([t for t, d in in_degree.items() if d == 0])
        order = []
        while queue:
            node = queue.popleft()
            order.append(node)
            for neighbor in self.graph.get(node, []):
                in_degree[neighbor] -= 1
                if in_degree[neighbor] == 0:
                    queue.append(neighbor)
        return order

    def get_ready_tasks(self, completed_ids: set) -> List[str]:
        ready = []
        for tid, task in self.tasks.items():
            if task.status != TaskStatus.PENDING:
                continue
            deps = self.reverse_graph.get(tid, [])
            if all(d in completed_ids for d in deps):
                ready.append(tid)
        return ready

    def get_failed_tasks(self) -> List[str]:
        return [tid for tid, t in self.tasks.items() if t.status == TaskStatus.FAILED]


class CommunicationBus:
    def __init__(self):
        self.message_queue: deque = deque()
        self.sent_messages: List[AgentMessage] = []
        self.handlers: Dict[str, List[Callable]] = defaultdict(list)

    def publish(self, message: AgentMessage):
        self.message_queue.append(message)
        self.sent_messages.append(message)
        for handler in self.handlers.get(message.message_type, []):
            try:
                handler(message)
            except Exception:
                pass

    def subscribe(self, message_type: str, handler: Callable):
        self.handlers[message_type].append(handler)

    def deliver(self, agent: BaseAgent) -> Optional[AgentMessage]:
        for msg in list(self.message_queue):
            if msg.receiver_id == agent.agent_id and not msg.is_expired():
                self.message_queue.remove(msg)
                return msg
        return None

    def broadcast(self, message: AgentMessage, agents: List[BaseAgent]):
        for agent in agents:
            msg = AgentMessage(
                sender_id=message.sender_id,
                receiver_id=agent.agent_id,
                content=message.content,
                message_type=message.message_type,
                priority=message.priority,
            )
            self.publish(msg)


class MultiAgentOrchestrator:
    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self.collective_memory = CivicMemory(max_entries=2000)
        self.collective_intelligence = CollectiveIntelligence()
        self.negotiation = AgentNegotiation()
        self.communication_bus = CommunicationBus()
        self.dag_executor = DAGExecutor()
        self.phase = OrchestrationPhase.IDLE
        self.execution_history: List[Dict[str, Any]] = []
        self._init_agents()
        self._setup_communication()
        self._init_agent_memory()

    def _init_agents(self):
        agent_classes = [
            TransportationIntelligenceAgent,
            UtilityOptimizationAgent,
            DisasterResponseAgent,
            EnvironmentalIntelligenceAgent,
            InfrastructureRecoveryAgent,
            HealthcareCoordinationAgent,
            GovernanceIntelligenceAgent,
            UrbanPlanningAgent,
            EmergencyRoutingAgent,
            TrafficCognitionAgent,
            CitizenServicesAgent,
            InfrastructureSecurityAgent,
            PredictiveRiskAgent,
            SmartGridAgent,
        ]
        start_id = 1
        for cls in agent_classes:
            agent_id = f"agent-{start_id:03d}"
            agent = cls(agent_id=agent_id)
            self.agents[agent_id] = agent
            start_id += 1

    def _setup_communication(self):
        self.communication_bus.subscribe("command", self._on_command)
        self.communication_bus.subscribe("coordinate", self._on_coordinate)

    def _on_command(self, message: AgentMessage):
        agent = self.agents.get(message.receiver_id)
        if agent:
            agent.receive_message(message)

    def _on_coordinate(self, message: AgentMessage):
        for agent in self.agents.values():
            if agent.agent_id != message.sender_id:
                agent.receive_message(message)

    def _init_agent_memory(self):
        seeds = [
            ("civic_mission", {"goal": "autonomous city infrastructure optimization", "version": "1.0.0"}, 1.0),
            ("system_launch", {"timestamp": time.time(), "agents": len(self.agents)}, 0.9),
            ("governance_rules", {"consensus_threshold": 0.67, "max_negotiation_rounds": 5}, 0.8),
        ]
        for key, value, importance in seeds:
            self.collective_memory.remember(key, value, importance)

    def get_orchestration_state(self) -> dict:
        return {
            "phase": self.phase.value,
            "agent_count": len(self.agents),
            "active_agents": sum(1 for a in self.agents.values() if a.lifecycle == AgentLifecycle.IDLE),
            "failed_agents": sum(1 for a in self.agents.values() if a.lifecycle == AgentLifecycle.FAILED),
            "pending_tasks": len(self.dag_executor.tasks),
            "execution_history_count": len(self.execution_history),
            "negotiation_proposals": len(self.negotiation.proposals),
            "settled_negotiations": self.negotiation.get_settled_count(),
            "memory_entries": len(self.collective_memory.entries),
        }

    def orchestrate(self, goal: str, context: dict = None) -> dict:
        orchestration_id = str(uuid.uuid4())
        self.phase = OrchestrationPhase.TASK_DECOMPOSITION

        tasks = self._decompose_goal(goal, context or {})
        self.phase = OrchestrationPhase.AGENT_SELECTION

        assignments = self._assign_tasks(tasks)
        self.phase = OrchestrationPhase.EXECUTION

        results = self._execute_tasks(assignments)
        self.phase = OrchestrationPhase.CONSENSUS_BUILDING

        consensus = self.collective_intelligence.propose_consensus(
            goal, [{"id": k, "result": v} for k, v in results.items()],
            list(self.agents.values())
        )
        self.phase = OrchestrationPhase.VALIDATION

        if self._validate_results(results, consensus):
            self.phase = OrchestrationPhase.COMPLETED
        else:
            self._rollback(results)

        record = {
            "orchestration_id": orchestration_id,
            "goal": goal,
            "phase": self.phase.value,
            "tasks_created": len(tasks),
            "tasks_completed": sum(1 for t in self.dag_executor.tasks.values() if t.status == TaskStatus.COMPLETED),
            "consensus_reached": any(c.get("consensus_reached") for c in consensus.values()) if consensus else False,
            "timestamp": time.time(),
        }
        self.execution_history.append(record)
        self.collective_memory.remember(f"orchestration:{orchestration_id}", record, importance=0.7)

        return record

    def _decompose_goal(self, goal: str, context: dict) -> List[OrchestrationTask]:
        tasks = []
        if "traffic" in goal.lower() or "congestion" in goal.lower():
            tasks.extend([
                OrchestrationTask(
                    task_id=str(uuid.uuid4()),
                    description="Analyze current traffic patterns",
                    required_roles=[AgentRole.TRAFFIC_COGNITION],
                    priority=1,
                    dependencies=[],
                    status=TaskStatus.PENDING,
                ),
                OrchestrationTask(
                    task_id=str(uuid.uuid4()),
                    description="Optimize traffic signal timings",
                    required_roles=[AgentRole.TRANSPORTATION_INTELLIGENCE],
                    priority=2,
                    dependencies=[],
                    status=TaskStatus.PENDING,
                ),
                OrchestrationTask(
                    task_id=str(uuid.uuid4()),
                    description="Coordinate emergency routing if needed",
                    required_roles=[AgentRole.EMERGENCY_ROUTING],
                    priority=1,
                    dependencies=[],
                    status=TaskStatus.PENDING,
                ),
            ])
        if "grid" in goal.lower() or "energy" in goal.lower() or "power" in goal.lower():
            tasks.extend([
                OrchestrationTask(
                    task_id=str(uuid.uuid4()),
                    description="Balance smart grid load",
                    required_roles=[AgentRole.SMART_GRID],
                    priority=1,
                    dependencies=[],
                    status=TaskStatus.PENDING,
                ),
                OrchestrationTask(
                    task_id=str(uuid.uuid4()),
                    description="Optimize utility distribution",
                    required_roles=[AgentRole.UTILITY_OPTIMIZATION],
                    priority=2,
                    dependencies=[],
                    status=TaskStatus.PENDING,
                ),
            ])
        if "disaster" in goal.lower() or "emergency" in goal.lower() or "crisis" in goal.lower():
            tasks.extend([
                OrchestrationTask(
                    task_id=str(uuid.uuid4()),
                    description="Coordinate disaster response",
                    required_roles=[AgentRole.DISASTER_RESPONSE],
                    priority=1,
                    dependencies=[],
                    status=TaskStatus.PENDING,
                ),
                OrchestrationTask(
                    task_id=str(uuid.uuid4()),
                    description="Activate infrastructure recovery",
                    required_roles=[AgentRole.INFRASTRUCTURE_RECOVERY],
                    priority=1,
                    dependencies=[],
                    status=TaskStatus.PENDING,
                ),
                OrchestrationTask(
                    task_id=str(uuid.uuid4()),
                    description="Allocate healthcare resources",
                    required_roles=[AgentRole.HEALTHCARE_COORDINATION],
                    priority=2,
                    dependencies=[],
                    status=TaskStatus.PENDING,
                ),
            ])
        if not tasks:
            tasks.append(
                OrchestrationTask(
                    task_id=str(uuid.uuid4()),
                    description=f"General cognition: {goal[:50]}",
                    required_roles=[AgentRole.GOVERNANCE_INTELLIGENCE],
                    priority=1,
                    dependencies=[],
                    status=TaskStatus.PENDING,
                )
            )
        return tasks

    def _assign_tasks(self, tasks: List[OrchestrationTask]) -> Dict[str, str]:
        assignments: Dict[str, str] = {}
        for task in tasks:
            assigned = False
            for role in task.required_roles:
                for agent_id, agent in self.agents.items():
                    if agent.role == role and agent.lifecycle != AgentLifecycle.FAILED:
                        task.assigned_agents.append(agent_id)
                        assignments[task.task_id] = agent_id
                        task.status = TaskStatus.ASSIGNED
                        assigned = True
                        break
                if assigned:
                    break
            if not assigned:
                task.status = TaskStatus.FAILED
        return assignments

    def _execute_tasks(self, assignments: Dict[str, str]) -> Dict[str, dict]:
        results: Dict[str, dict] = {}
        for task_id, agent_id in assignments.items():
            task = self.dag_executor.tasks.get(task_id)
            if not task:
                continue
            agent = self.agents.get(agent_id)
            if not agent:
                continue
            task.status = TaskStatus.IN_PROGRESS
            try:
                result = agent.execute_action(
                    task.description.lower().replace(" ", "_")[:40],
                    {"task_id": task_id, "goal": task.description},
                )
                task.result = result
                task.status = TaskStatus.COMPLETED
                task.completed_at = time.time()
                results[task_id] = result
            except Exception as e:
                task.status = TaskStatus.FAILED
                results[task_id] = {"error": str(e)}
        return results

    def _validate_results(self, results: dict, consensus: dict) -> bool:
        if not results:
            return False
        if any("error" in (r or {}) for r in results.values()):
            return False
        if consensus:
            scores = [c.get("score", 0) for c in consensus.values()]
            if scores and max(scores) < 0.5:
                return False
        return True

    def _rollback(self, results: dict):
        for task_id, task in self.dag_executor.tasks.items():
            if task.status in (TaskStatus.IN_PROGRESS, TaskStatus.COMPLETED):
                task.status = TaskStatus.ROLLED_BACK

    def send_command(self, agent_id: str, action: str, params: dict = None) -> dict:
        agent = self.agents.get(agent_id)
        if not agent:
            return {"status": "error", "message": f"Agent {agent_id} not found"}
        message = AgentMessage(
            sender_id="orchestrator",
            receiver_id=agent_id,
            content={"action": action, "params": params or {}},
            message_type="command",
            priority=1,
        )
        response = agent.receive_message(message)
        return {
            "status": "success",
            "agent_id": agent_id,
            "agent_name": agent.name,
            "action": action,
            "response": response.content if response else {"status": "processed"},
        }

    def get_agent_status(self, agent_id: str) -> Optional[dict]:
        agent = self.agents.get(agent_id)
        return agent.get_status() if agent else None

    def trigger_negotiation(self, resource_type: str, amount: float, requesting_agent_id: str, urgency: str = "normal") -> dict:
        agent = self.agents.get(requesting_agent_id)
        if not agent:
            return {"status": "error", "message": "Agent not found"}

        proposal = NegotiationProposal(
            agent_id=requesting_agent_id,
            resource_type=resource_type,
            requested_amount=amount,
            urgency=urgency,
        )
        proposal_id = self.negotiation.submit_proposal(proposal)

        responses = []
        for other_id, other_agent in self.agents.items():
            if other_id != requesting_agent_id and other_agent.lifecycle != AgentLifecycle.FAILED:
                response = self.negotiation.negotiate(proposal_id, other_id, np.random.random() > 0.6)
                responses.append({"agent_id": other_id, "agent_name": other_agent.name, "response": response})

        return {
            "proposal_id": proposal_id,
            "requesting_agent": agent.name,
            "resource_type": resource_type,
            "amount": amount,
            "urgency": urgency,
            "responses": responses,
        }

    def get_all_agents_status(self) -> List[dict]:
        return [agent.get_status() for agent in self.agents.values()]

    def get_collective_intelligence_metrics(self) -> dict:
        consensus_metrics = self.collective_intelligence.get_collective_metrics()
        return {
            **consensus_metrics,
            "negotiation_settlements": self.negotiation.get_settled_count(),
            "resource_allocation": self.negotiation.get_resource_allocation_summary(),
            "collective_memory_size": len(self.collective_memory.entries),
            "orchestration_executions": len(self.execution_history),
            "agent_reliability": {
                agent_id: agent.performance_metrics["reliability"]
                for agent_id, agent in self.agents.items()
            },
            "average_agent_accuracy": round(
                sum(a.performance_metrics["accuracy"] for a in self.agents.values()) / max(len(self.agents), 1), 4
            ),
        }
