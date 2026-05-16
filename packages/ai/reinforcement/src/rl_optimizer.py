import numpy as np
import time
import math
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field
from collections import defaultdict
from enum import Enum


class ActionSpace(Enum):
    TRAFFIC_SIGNAL = "traffic_signal"
    GRID_DISTRIBUTION = "grid_distribution"
    RESOURCE_ALLOCATION = "resource_allocation"


@dataclass
class StateSpace:
    dimensions: Dict[str, int]
    bounds: Dict[str, Tuple[float, float]]

    def discretize(self, values: Dict[str, float]) -> int:
        idx = 0
        stride = 1
        for dim, size in self.dimensions.items():
            val = values.get(dim, 0.0)
            lo, hi = self.bounds.get(dim, (0.0, 1.0))
            normalized = (val - lo) / (hi - lo) if hi > lo else 0.0
            bin_idx = min(int(normalized * size), size - 1)
            idx += bin_idx * stride
            stride *= size
        return idx


@dataclass
class Experience:
    state: int
    action: int
    reward: float
    next_state: int
    done: bool
    timestamp: float = field(default_factory=time.time)


class QLearningOptimizer:
    def __init__(self, state_space: StateSpace, n_actions: int, alpha: float = 0.1, gamma: float = 0.95, epsilon: float = 0.1):
        self.state_space = state_space
        self.n_actions = n_actions
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        total_states = 1
        for size in state_space.dimensions.values():
            total_states *= size
        self.q_table: Dict[int, np.ndarray] = defaultdict(lambda: np.zeros(n_actions))
        self.experiences: List[Experience] = []
        self.episode_rewards: List[float] = []
        self.current_episode_reward = 0.0
        self.steps = 0
        self.training_episodes = 0

    def select_action(self, state: int, greedy: bool = False) -> int:
        if not greedy and np.random.random() < self.epsilon:
            return np.random.randint(self.n_actions)
        q_values = self.q_table[state]
        return int(np.argmax(q_values))

    def update(self, state: int, action: int, reward: float, next_state: int, done: bool = False):
        self.steps += 1
        self.current_episode_reward += reward
        q_values = self.q_table[state]
        next_q = self.q_table[next_state]
        td_target = reward + self.gamma * float(np.max(next_q)) * (1 - int(done))
        td_error = td_target - q_values[action]
        q_values[action] += self.alpha * td_error
        self.experiences.append(Experience(state, action, reward, next_state, done))
        if done:
            self.episode_rewards.append(self.current_episode_reward)
            self.current_episode_reward = 0.0
            self.training_episodes += 1

    def get_policy(self) -> Dict[str, Any]:
        return {
            "algorithm": "q_learning",
            "alpha": self.alpha,
            "gamma": self.gamma,
            "epsilon": self.epsilon,
            "state_space_size": len(self.q_table),
            "n_actions": self.n_actions,
            "training_steps": self.steps,
            "episodes_completed": self.training_episodes,
        }

    def get_metrics(self) -> Dict[str, Any]:
        rewards = self.episode_rewards[-100:] if self.episode_rewards else [0.0]
        return {
            "algorithm": "q_learning",
            "total_steps": self.steps,
            "total_episodes": self.training_episodes,
            "average_reward_last_100": round(float(np.mean(rewards)), 4),
            "max_reward": round(float(np.max(rewards)), 4) if rewards else 0.0,
            "min_reward": round(float(np.min(rewards)), 4) if rewards else 0.0,
            "reward_std": round(float(np.std(rewards)), 4) if len(rewards) > 1 else 0.0,
            "convergence_estimate": "converged" if self.training_episodes > 50 and np.std(rewards[-20:]) < 0.1 else "training",
            "q_table_size": len(self.q_table),
        }


class PolicyGradientOptimizer:
    def __init__(self, state_space: StateSpace, n_actions: int, learning_rate: float = 0.01):
        self.state_space = state_space
        self.n_actions = n_actions
        self.learning_rate = learning_rate
        self.policy_params: Dict[int, np.ndarray] = defaultdict(lambda: np.ones(n_actions) / n_actions)
        self.trajectories: List[List[Experience]] = []
        self.current_trajectory: List[Experience] = []
        self.episode_rewards: List[float] = []
        self.current_episode_reward = 0.0
        self.steps = 0
        self.training_episodes = 0

    def select_action(self, state: int) -> int:
        probs = self.policy_params[state]
        probs = probs / probs.sum()
        return int(np.random.choice(self.n_actions, p=probs))

    def update(self, state: int, action: int, reward: float, next_state: int, done: bool = False):
        self.steps += 1
        self.current_episode_reward += reward
        self.current_trajectory.append(Experience(state, action, reward, next_state, done))
        if done:
            G = 0.0
            discounted_rewards = []
            for exp in reversed(self.current_trajectory):
                G = exp.reward + 0.95 * G
                discounted_rewards.insert(0, G)
            discounted_rewards = np.array(discounted_rewards)
            if np.std(discounted_rewards) > 0:
                discounted_rewards = (discounted_rewards - np.mean(discounted_rewards)) / np.std(discounted_rewards)
            for exp, G in zip(self.current_trajectory, discounted_rewards):
                probs = self.policy_params[exp.state]
                probs[exp.action] += self.learning_rate * G * (1 - probs[exp.action])
                self.policy_params[exp.state] = np.maximum(probs, 1e-8)
            self.episode_rewards.append(self.current_episode_reward)
            self.current_episode_reward = 0.0
            self.trajectories.append(self.current_trajectory)
            self.current_trajectory = []
            self.training_episodes += 1

    def get_policy(self) -> Dict[str, Any]:
        return {
            "algorithm": "policy_gradient",
            "learning_rate": self.learning_rate,
            "gamma": 0.95,
            "state_space_size": len(self.policy_params),
            "n_actions": self.n_actions,
            "training_steps": self.steps,
            "episodes_completed": self.training_episodes,
        }

    def get_metrics(self) -> Dict[str, Any]:
        rewards = self.episode_rewards[-100:] if self.episode_rewards else [0.0]
        return {
            "algorithm": "policy_gradient",
            "total_steps": self.steps,
            "total_episodes": self.training_episodes,
            "average_reward_last_100": round(float(np.mean(rewards)), 4),
            "max_reward": round(float(np.max(rewards)), 4) if rewards else 0.0,
            "min_reward": round(float(np.min(rewards)), 4) if rewards else 0.0,
            "reward_std": round(float(np.std(rewards)), 4) if len(rewards) > 1 else 0.0,
        }


class MultiArmedBanditOptimizer:
    def __init__(self, n_arms: int, epsilon: float = 0.1):
        self.n_arms = n_arms
        self.epsilon = epsilon
        self.q_values = np.zeros(n_arms)
        self.arm_counts = np.zeros(n_arms)
        self.total_pulls = 0
        self.reward_history: List[float] = []
        self.regret: List[float] = [0.0]

    def select_arm(self) -> int:
        self.total_pulls += 1
        if np.random.random() < self.epsilon:
            return np.random.randint(self.n_arms)
        return int(np.argmax(self.q_values))

    def update(self, arm: int, reward: float):
        self.arm_counts[arm] += 1
        n = self.arm_counts[arm]
        self.q_values[arm] += (reward - self.q_values[arm]) / n
        self.reward_history.append(reward)
        optimal_reward = max(self.q_values)
        current_regret = optimal_reward * self.total_pulls - sum(self.reward_history)
        self.regret.append(current_regret)

    def get_policy(self) -> Dict[str, Any]:
        return {
            "algorithm": "multi_armed_bandit",
            "epsilon": self.epsilon,
            "n_arms": self.n_arms,
            "total_pulls": self.total_pulls,
            "arm_pulls": self.arm_counts.tolist(),
            "estimated_values": self.q_values.tolist(),
        }

    def get_metrics(self) -> Dict[str, Any]:
        recent = self.reward_history[-100:] if self.reward_history else [0.0]
        return {
            "algorithm": "multi_armed_bandit",
            "total_pulls": self.total_pulls,
            "average_reward_last_100": round(float(np.mean(recent)), 4),
            "cumulative_regret": round(float(self.regret[-1] if self.regret else 0.0), 4),
            "best_arm": int(np.argmax(self.q_values)),
            "best_arm_value": round(float(np.max(self.q_values)), 4),
        }


class RLOptimizer:
    def __init__(self):
        self.traffic_state = StateSpace(
            dimensions={"time": 24, "congestion": 10, "day": 7, "weather": 3},
            bounds={"time": (0, 24), "congestion": (0, 1), "day": (0, 7), "weather": (0, 2)},
        )
        self.grid_state = StateSpace(
            dimensions={"load": 20, "renewable": 10, "hour": 24, "season": 4},
            bounds={"load": (0, 5000), "renewable": (0, 2000), "hour": (0, 24), "season": (0, 4)},
        )
        self.resource_state = StateSpace(
            dimensions={"demand": 10, "supply": 10, "urgency": 5, "time": 24},
            bounds={"demand": (0, 1), "supply": (0, 1), "urgency": (0, 1), "time": (0, 24)},
        )

        self.traffic_ql = QLearningOptimizer(self.traffic_state, n_actions=12, alpha=0.1, gamma=0.9, epsilon=0.15)
        self.grid_bandit = MultiArmedBanditOptimizer(n_arms=10, epsilon=0.1)
        self.resource_pg = PolicyGradientOptimizer(self.resource_state, n_actions=8, learning_rate=0.01)

    def optimize_traffic(self, state: Dict[str, float]) -> Dict[str, Any]:
        s = self.traffic_state.discretize(state)
        action = self.traffic_ql.select_action(s)
        reward = self._simulate_traffic_reward(state, action)
        next_s = self.traffic_state.discretize({
            "time": (state.get("time", 12) + 1) % 24,
            "congestion": max(0, min(1, state.get("congestion", 0.5) + np.random.uniform(-0.1, 0.1))),
            "day": state.get("day", 1),
            "weather": state.get("weather", 0),
        })
        self.traffic_ql.update(s, action, reward, next_s)
        return {
            "state": s,
            "action": action,
            "reward": round(reward, 4),
            "signal_phase": f"phase_{action % 4 + 1}",
            "green_duration_s": max(15, min(120, action * 10)),
            "optimization": "q_learning",
        }

    def optimize_grid(self, state: Dict[str, float]) -> Dict[str, Any]:
        arm = self.grid_bandit.select_arm()
        reward = self._simulate_grid_reward(state, arm)
        self.grid_bandit.update(arm, reward)
        return {
            "arm_selected": arm,
            "reward": round(reward, 4),
            "distribution_strategy": f"strategy_{arm + 1}",
            "load_balance_ratio": round(float(np.random.uniform(0.7, 0.99)), 3),
            "optimization": "multi_armed_bandit",
        }

    def optimize_resources(self, state: Dict[str, float]) -> Dict[str, Any]:
        s = self.resource_state.discretize(state)
        action = self.resource_pg.select_action(s)
        reward = self._simulate_resource_reward(state, action)
        next_s = self.resource_state.discretize({
            "demand": max(0, min(1, state.get("demand", 0.5) + np.random.uniform(-0.05, 0.05))),
            "supply": max(0, min(1, state.get("supply", 0.5) - reward * 0.01)),
            "urgency": state.get("urgency", 0.3),
            "time": (state.get("time", 12) + 1) % 24,
        })
        self.resource_pg.update(s, action, reward, next_s, done=np.random.random() < 0.05)
        return {
            "state": s,
            "action": action,
            "reward": round(reward, 4),
            "allocation_plan": f"plan_{action + 1}",
            "efficiency_gain": round(float(np.random.uniform(0.05, 0.25)), 3),
            "optimization": "policy_gradient",
        }

    def _simulate_traffic_reward(self, state: Dict[str, float], action: int) -> float:
        congestion = state.get("congestion", 0.5)
        time_val = state.get("time", 12)
        peak_penalty = 0.3 if (7 <= time_val <= 9 or 16 <= time_val <= 19) else 0.0
        action_efficiency = 1.0 - (action % 12) / 12.0 * 0.5
        reward = (1.0 - congestion) * 0.6 + action_efficiency * 0.4 - peak_penalty
        return float(np.clip(reward + np.random.normal(0, 0.02), 0, 1))

    def _simulate_grid_reward(self, state: Dict[str, float], arm: int) -> float:
        load = state.get("load", 2000)
        renewable = state.get("renewable", 500)
        balance = 1.0 - abs(load - 2500) / 2500
        renewable_bonus = min(renewable / 2000, 1.0) * 0.3
        arm_bonus = 1.0 - (arm / self.grid_bandit.n_arms) * 0.2
        reward = balance * 0.5 + renewable_bonus + arm_bonus * 0.2
        return float(np.clip(reward + np.random.normal(0, 0.03), 0, 2))

    def _simulate_resource_reward(self, state: Dict[str, float], action: int) -> float:
        demand = state.get("demand", 0.5)
        supply = state.get("supply", 0.5)
        coverage = min(supply / max(demand, 0.01), 1.0)
        urgency = state.get("urgency", 0.3)
        action_relevance = 1.0 - abs(action - int(urgency * 8)) / 8.0
        reward = coverage * 0.5 + urgency * 0.3 + action_relevance * 0.2
        return float(np.clip(reward + np.random.normal(0, 0.02), 0, 1))

    def get_policies(self) -> Dict[str, Any]:
        return {
            "traffic_q_learning": self.traffic_ql.get_policy(),
            "grid_multi_armed_bandit": self.grid_bandit.get_policy(),
            "resource_policy_gradient": self.resource_pg.get_policy(),
        }

    def get_metrics(self) -> Dict[str, Any]:
        return {
            "traffic_q_learning": self.traffic_ql.get_metrics(),
            "grid_multi_armed_bandit": self.grid_bandit.get_metrics(),
            "resource_policy_gradient": self.resource_pg.get_metrics(),
            "total_interactions": self.traffic_ql.steps + self.grid_bandit.total_pulls + self.resource_pg.steps,
        }
