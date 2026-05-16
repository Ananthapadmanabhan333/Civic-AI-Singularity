import numpy as np
import math
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass, field


@dataclass
class RiskFactor:
    name: str
    value: float
    weight: float
    threshold: float
    category: str


@dataclass
class RiskAssessment:
    overall_score: float
    probability: float
    impact: float
    risk_level: str
    factors: List[RiskFactor]
    mitigation_actions: List[str]
    monte_carlo_ci: Tuple[float, float]
    aggregation_details: Dict[str, Any]


@dataclass
class MitigationStrategy:
    action: str
    priority: str
    cost_estimate: str
    effectiveness: float
    timeline: str


class ProbabilisticRiskEngine:
    def __init__(self, n_simulations: int = 10000):
        self.n_simulations = n_simulations

    def monte_carlo_simulation(self, factors: List[RiskFactor]) -> Tuple[np.ndarray, float, float]:
        weights = np.array([f.weight for f in factors])
        weights = weights / weights.sum()
        n = len(factors)

        results = np.zeros(self.n_simulations)
        for i in range(self.n_simulations):
            sampled = np.array([
                np.random.triangular(
                    f.value * 0.5,
                    f.value,
                    f.value * 1.5
                ) for f in factors
            ])
            results[i] = np.dot(sampled, weights)

        ci_lower = float(np.percentile(results, 5))
        ci_upper = float(np.percentile(results, 95))
        return results, ci_lower, ci_upper


class RiskAggregator:
    @staticmethod
    def aggregate_risk(factors: List[RiskFactor]) -> float:
        if not factors:
            return 0.0
        weights = np.array([f.weight for f in factors])
        weights = weights / weights.sum()
        values = np.array([f.value for f in factors])
        return float(np.dot(values, weights))

    @staticmethod
    def compute_dominant_factors(factors: List[RiskFactor], top_n: int = 3) -> List[RiskFactor]:
        scored = sorted(factors, key=lambda f: f.value * f.weight, reverse=True)
        return scored[:top_n]


class ImpactAnalyzer:
    IMPACT_LEVELS = {
        "critical": (0.8, 1.0, "Imminent threat requiring immediate action"),
        "high": (0.6, 0.8, "Significant risk requiring prompt mitigation"),
        "medium": (0.4, 0.6, "Moderate risk requiring planned intervention"),
        "low": (0.2, 0.4, "Acceptable risk with monitoring"),
        "negligible": (0.0, 0.2, "Minimal risk, routine operations"),
    }

    @classmethod
    def classify_risk(cls, score: float) -> str:
        for level, (lo, hi, _) in cls.IMPACT_LEVELS.items():
            if lo <= score < hi:
                return level
        return "negligible"

    @classmethod
    def compute_impact(cls, score: float, probability: float) -> float:
        return score * probability


class MitigationGenerator:
    MITIGATION_TEMPLATES: Dict[str, List[str]] = {
        "critical": [
            "Activate emergency response protocol",
            "Deploy redundant infrastructure immediately",
            "Dispatch rapid response teams to affected zones",
            "Initiate automated failover systems",
        ],
        "high": [
            "Schedule priority maintenance within 24 hours",
            "Increase monitoring frequency to real-time",
            "Allocate contingency resources to at-risk areas",
            "Implement temporary operational restrictions",
        ],
        "medium": [
            "Schedule maintenance within the weekly cycle",
            "Enhance monitoring to hourly checks",
            "Review and update risk mitigation plans",
            "Conduct targeted inspections of affected systems",
        ],
        "low": [
            "Continue standard monitoring protocols",
            "Include in next scheduled review cycle",
            "Document for trend analysis",
            "No immediate action required",
        ],
        "negligible": [
            "No action required",
            "Continue routine operations",
            "Monitor during regular inspections",
        ],
    }

    @classmethod
    def generate_mitigations(cls, risk_level: str, factors: List[RiskFactor]) -> List[str]:
        mitigations = list(cls.MITIGATION_TEMPLATES.get(risk_level, cls.MITIGATION_TEMPLATES["low"]))
        for factor in factors:
            if factor.value > factor.threshold:
                mitigations.append(f"Address elevated risk in {factor.name}: reduce from {factor.value:.2f} to below {factor.threshold:.2f}")
        return mitigations


class RiskAnalyzer:
    def __init__(self):
        self.probabilistic_engine = ProbabilisticRiskEngine()
        self.aggregator = RiskAggregator()
        self.impact_analyzer = ImpactAnalyzer()
        self.mitigation_generator = MitigationGenerator()

    def analyze(
        self,
        factor_values: List[Dict[str, Any]],
    ) -> RiskAssessment:
        factors = [
            RiskFactor(
                name=f["name"],
                value=f.get("value", 0.5),
                weight=f.get("weight", 1.0),
                threshold=f.get("threshold", 0.7),
                category=f.get("category", "general"),
            )
            for f in factor_values
        ]

        overall_score = self.aggregator.aggregate_risk(factors)
        dominant = self.aggregator.compute_dominant_factors(factors)

        mc_results, ci_lower, ci_upper = self.probabilistic_engine.monte_carlo_simulation(factors)
        probability = float(np.mean(mc_results > 0.5))
        impact = self.impact_analyzer.compute_impact(overall_score, probability)
        risk_level = self.impact_analyzer.classify_risk(overall_score)
        mitigations = self.mitigation_generator.generate_mitigations(risk_level, dominant)

        return RiskAssessment(
            overall_score=round(overall_score, 4),
            probability=round(probability, 4),
            impact=round(impact, 4),
            risk_level=risk_level,
            factors=factors,
            mitigation_actions=mitigations,
            monte_carlo_ci=(round(ci_lower, 4), round(ci_upper, 4)),
            aggregation_details={
                "n_factors": len(factors),
                "dominant_factors": [f.name for f in dominant],
                "monte_carlo_mean": round(float(np.mean(mc_results)), 4),
                "monte_carlo_std": round(float(np.std(mc_results)), 4),
                "risk_exposure": round(overall_score * probability, 4),
            },
        )
