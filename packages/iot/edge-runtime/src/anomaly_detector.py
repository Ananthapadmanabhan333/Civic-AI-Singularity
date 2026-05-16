import numpy as np
from collections import deque
from typing import List, Tuple, Optional
from dataclasses import dataclass
import math
import time

@dataclass
class AnomalyResult:
    is_anomaly: bool
    score: float
    z_score: float
    threshold: float
    type: str
    severity: str
    timestamp: float
    value: float
    baseline: float

class AdaptiveAnomalyDetector:
    def __init__(self, window_size: int = 100, z_threshold: float = 2.5, min_samples: int = 30):
        self.window = deque(maxlen=window_size)
        self.window_size = window_size
        self.z_threshold = z_threshold
        self.min_samples = min_samples
        self.mean = 0.0
        self.std = 1.0
        self.adaptive_threshold = z_threshold

    def update(self, value: float) -> Optional[AnomalyResult]:
        timestamp = time.time()
        self.window.append(value)

        if len(self.window) < self.min_samples:
            return None

        self.mean = np.mean(self.window)
        self.std = max(np.std(self.window), 1e-8)

        z_score = abs((value - self.mean) / self.std)

        # Adaptive threshold adjustment
        self.adaptive_threshold = self.z_threshold * (1 + 0.1 * math.sin(timestamp / 3600))

        is_anomaly = z_score > self.adaptive_threshold

        if is_anomaly:
            if z_score > self.adaptive_threshold * 2:
                severity = "critical"
            elif z_score > self.adaptive_threshold * 1.5:
                severity = "high"
            else:
                severity = "warning"

            return AnomalyResult(
                is_anomaly=True,
                score=min(z_score / self.adaptive_threshold, 1.0),
                z_score=z_score,
                threshold=self.adaptive_threshold,
                type="z_score_deviation",
                severity=severity,
                timestamp=timestamp,
                value=value,
                baseline=float(self.mean),
            )
        return None

    def get_statistics(self) -> dict:
        return {
            "mean": float(self.mean),
            "std": float(self.std),
            "threshold": self.adaptive_threshold,
            "samples": len(self.window),
            "window_size": self.window_size,
        }


class SeasonalAnomalyDetector:
    def __init__(self, period: int = 24, z_threshold: float = 2.0):
        self.period = period
        self.z_threshold = z_threshold
        self.historical: dict[int, List[float]] = {}

    def update(self, value: float, time_index: int) -> Optional[AnomalyResult]:
        bucket = time_index % self.period
        if bucket not in self.historical:
            self.historical[bucket] = []
        self.historical[bucket].append(value)

        if len(self.historical[bucket]) < 5:
            return None

        mean = np.mean(self.historical[bucket])
        std = max(np.std(self.historical[bucket]), 1e-8)
        z_score = abs((value - mean) / std)

        if z_score > self.z_threshold:
            return AnomalyResult(
                is_anomaly=True,
                score=min(z_score / self.z_threshold, 1.0),
                z_score=z_score,
                threshold=self.z_threshold,
                type="seasonal_deviation",
                severity="high" if z_score > self.z_threshold * 1.5 else "warning",
                timestamp=time.time(),
                value=value,
                baseline=float(mean),
            )
        return None


class MovingAverageDetector:
    def __init__(self, short_window: int = 10, long_window: int = 50, threshold: float = 2.0):
        self.short_window = short_window
        self.long_window = long_window
        self.threshold = threshold
        self.values: List[float] = []

    def update(self, value: float) -> Optional[AnomalyResult]:
        self.values.append(value)
        if len(self.values) < self.long_window:
            return None

        short_ma = np.mean(self.values[-self.short_window:])
        long_ma = np.mean(self.values[-self.long_window:])
        deviation = abs(short_ma - long_ma) / max(long_ma, 1e-8)
        std = np.std(self.values[-self.long_window:])

        if deviation > self.threshold * (std / max(long_ma, 1e-8)):
            return AnomalyResult(
                is_anomaly=True,
                score=min(deviation / self.threshold, 1.0),
                z_score=deviation,
                threshold=self.threshold,
                type="moving_average_deviation",
                severity="warning",
                timestamp=time.time(),
                value=value,
                baseline=float(long_ma),
            )
        return None


class EnsembleAnomalyDetector:
    def __init__(self):
        self.detectors = {
            "adaptive": AdaptiveAnomalyDetector(),
            "seasonal": SeasonalAnomalyDetector(),
            "moving_avg": MovingAverageDetector(),
        }

    def update(self, value: float, time_index: int = 0) -> List[AnomalyResult]:
        results = []
        for name, detector in self.detectors.items():
            if hasattr(detector, 'update'):
                if name == "seasonal":
                    result = detector.update(value, time_index)
                else:
                    result = detector.update(value)
                if result:
                    results.append(result)
        return results

    def get_ensemble_score(self, value: float, time_index: int = 0) -> float:
        results = self.update(value, time_index)
        if not results:
            return 0.0
        return max(r.score for r in results)
