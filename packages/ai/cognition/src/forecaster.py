import numpy as np
from typing import List, Tuple, Optional
from dataclasses import dataclass
from collections import deque


@dataclass
class ForecastResult:
    forecast: List[float]
    confidence_upper: List[float]
    confidence_lower: List[float]
    trend: List[float]
    seasonal: List[float]
    residual: List[float]
    anomaly_scores: List[float]
    mape: float


class ExponentialSmoother:
    def __init__(self, alpha: float = 0.3):
        self.alpha = alpha

    def fit_predict(self, series: np.ndarray, steps: int) -> np.ndarray:
        n = len(series)
        smoothed = np.zeros(n + steps)
        smoothed[0] = series[0]
        for i in range(1, n):
            smoothed[i] = self.alpha * series[i] + (1 - self.alpha) * smoothed[i - 1]
        last = smoothed[n - 1]
        for i in range(steps):
            smoothed[n + i] = last
        return smoothed[n:]


class HoltWinters:
    def __init__(self, alpha: float = 0.3, beta: float = 0.1, gamma: float = 0.1, season_period: int = 12):
        self.alpha = alpha
        self.beta = beta
        self.gamma = gamma
        self.season_period = season_period

    def fit_predict(self, series: np.ndarray, steps: int) -> np.ndarray:
        n = len(series)
        season = np.zeros(self.season_period)
        if n >= self.season_period:
            season = np.array([np.mean(series[i::self.season_period]) for i in range(self.season_period)])
            season = season - np.mean(season)

        level = np.mean(series[:self.season_period]) if n >= self.season_period else series[0]
        trend = 0.0
        forecast = np.zeros(steps)

        for i in range(n + steps):
            if i < n:
                last_level = level
                level = self.alpha * (series[i] - season[i % self.season_period]) + (1 - self.alpha) * (level + trend)
                trend = self.beta * (level - last_level) + (1 - self.beta) * trend
                season[i % self.season_period] = self.gamma * (series[i] - level) + (1 - self.gamma) * season[i % self.season_period]
            else:
                idx = i - n
                forecast[idx] = level + (idx + 1) * trend + season[i % self.season_period]
        return forecast


class ARIMASimulator:
    def __init__(self, ar_coeffs: List[float] = None, ma_coeffs: List[float] = None, diff_order: int = 1):
        self.ar_coeffs = ar_coeffs or [0.7, -0.2]
        self.ma_coeffs = ma_coeffs or [0.3]
        self.diff_order = diff_order

    def fit_predict(self, series: np.ndarray, steps: int) -> np.ndarray:
        diff = series
        for _ in range(self.diff_order):
            diff = np.diff(diff)
        if len(diff) == 0:
            return np.zeros(steps)

        residuals = np.random.normal(0, np.std(diff) * 0.1, size=steps)
        forecast = np.zeros(steps)
        p = len(self.ar_coeffs)
        q = len(self.ma_coeffs)
        history = deque(diff[-p:]) if len(diff) >= p else deque(np.pad(diff, (p - len(diff), 0)))
        error_history = deque([0.0] * q)

        for i in range(steps):
            ar_term = sum(c * history[-(j + 1)] for j, c in enumerate(self.ar_coeffs) if j < len(history))
            ma_term = sum(c * error_history[-(j + 1)] for j, c in enumerate(self.ma_coeffs) if j < len(error_history))
            val = ar_term + ma_term + residuals[i]
            forecast[i] = val
            history.append(val)
            history.popleft()
            error_history.append(residuals[i])
            error_history.popleft()

        for _ in range(self.diff_order):
            forecast = np.cumsum(forecast) + series[-1]
        return forecast


class TrendDecomposer:
    @staticmethod
    def decompose(series: np.ndarray, period: int = 12) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        n = len(series)
        trend = np.convolve(series, np.ones(period) / period, mode='same')
        detrended = series - trend
        seasonal = np.zeros(n)
        for i in range(period):
            idxs = np.arange(i, n, period)
            seasonal[idxs] = np.mean(detrended[idxs])
        seasonal = np.nan_to_num(seasonal)
        residual = series - trend - seasonal
        return trend, seasonal, residual

    @staticmethod
    def compute_seasonal_strength(seasonal: np.ndarray, residual: np.ndarray) -> float:
        var_s = np.var(seasonal)
        var_r = np.var(residual)
        if var_s + var_r == 0:
            return 0.0
        return max(0.0, min(1.0, 1.0 - var_r / (var_s + var_r)))


class EnsembleForecaster:
    def __init__(self):
        self.smoother = ExponentialSmoother()
        self.holt_winters = HoltWinters()
        self.arima = ARIMASimulator()
        self.decomposer = TrendDecomposer()
        self.season_period = 12

    def forecast(self, historical_data: List[float], steps: int = 24) -> ForecastResult:
        series = np.asarray(historical_data, dtype=np.float64)
        if len(series) == 0:
            return self._empty_result(steps)
        series = np.nan_to_num(series)

        f_ses = self.smoother.fit_predict(series, steps)
        f_hw = self.holt_winters.fit_predict(series, steps)
        f_arima = self.arima.fit_predict(series, steps)

        trend, seasonal, residual = self.decomposer.decompose(series, self.season_period)

        forecast = 0.4 * f_ses + 0.35 * f_hw + 0.25 * f_arima
        residual_std = np.std(residual) if len(residual) > 1 else 1.0
        z = 1.96
        confidence_upper = forecast + z * residual_std
        confidence_lower = forecast - z * residual_std

        trend_ext = np.pad(trend, (0, max(0, steps - len(trend))), 'edge')[:len(trend) + steps]
        seasonal_ext = np.pad(seasonal, (0, max(0, steps - len(seasonal))), 'wrap')[:len(seasonal) + steps]

        anomaly_scores = self._compute_anomaly_scores(series, forecast[:min(steps, len(series))])

        mape = self._compute_mape(series, forecast[:min(steps, len(series))])

        return ForecastResult(
            forecast=forecast.tolist(),
            confidence_upper=confidence_upper.tolist(),
            confidence_lower=confidence_lower.tolist(),
            trend=trend_ext.tolist(),
            seasonal=seasonal_ext.tolist(),
            residual=residual.tolist(),
            anomaly_scores=anomaly_scores,
            mape=mape,
        )

    def _compute_anomaly_scores(self, actual: np.ndarray, predicted: np.ndarray) -> List[float]:
        n = min(len(actual), len(predicted))
        if n == 0:
            return []
        errors = np.abs(actual[:n] - predicted[:n])
        if np.std(errors) == 0:
            return [0.0] * n
        scores = (errors - np.mean(errors)) / np.std(errors)
        scores = np.clip(scores, 0, 10) / 10.0
        return scores.tolist()

    def _compute_mape(self, actual: np.ndarray, predicted: np.ndarray) -> float:
        n = min(len(actual), len(predicted))
        if n == 0:
            return 0.0
        mask = actual[:n] != 0
        if not np.any(mask):
            return 0.0
        return float(np.mean(np.abs((actual[:n][mask] - predicted[:n][mask]) / actual[:n][mask])) * 100)

    def _empty_result(self, steps: int) -> ForecastResult:
        return ForecastResult(
            forecast=[0.0] * steps,
            confidence_upper=[0.0] * steps,
            confidence_lower=[0.0] * steps,
            trend=[0.0] * steps,
            seasonal=[0.0] * steps,
            residual=[0.0] * steps,
            anomaly_scores=[0.0] * steps,
            mape=0.0,
        )
