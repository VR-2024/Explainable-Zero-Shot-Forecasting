from dataclasses import replace
from typing import Any

import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing
import lightgbm as lgb

from src.config import Config
from src.models.baselines import (
    ARIMAForecaster,
    ProphetForecaster,
    XGBoostForecaster,
    LSTMForecaster,
    TransformerForecaster,
)
from src.models.chronos_model import ChronosForecaster
from src.hybrid.residual_correction import DualHybridCorrector


class BaseAdapter:
    def fit(self, train: pd.Series) -> None:
        raise NotImplementedError

    def predict(self, train: pd.Series, horizon: int) -> np.ndarray:
        raise NotImplementedError


class ForecasterAdapter(BaseAdapter):
    def __init__(self, forecaster: Any):
        self.f = forecaster

    def fit(self, train: pd.Series) -> None:
        self.f.fit(train)

    def predict(self, train: pd.Series, horizon: int) -> np.ndarray:
        return np.asarray(self.f.forecast(horizon), dtype=float)


class ETSAdapter(BaseAdapter):
    def __init__(self):
        self.model_fit = None

    def fit(self, train: pd.Series) -> None:
        model = ExponentialSmoothing(
            train.astype(float), trend="add", seasonal="add", seasonal_periods=12
        )
        self.model_fit = model.fit(optimized=True)

    def predict(self, train: pd.Series, horizon: int) -> np.ndarray:
        return np.asarray(self.model_fit.forecast(horizon), dtype=float)


class LightGBMAdapter(BaseAdapter):
    """LightGBM with lag features — same feature set as XGBoost for fair comparison."""

    def __init__(self, n_estimators: int = 200, num_leaves: int = 63,
                 learning_rate: float = 0.05):
        self.n_estimators = n_estimators
        self.num_leaves = num_leaves
        self.learning_rate = learning_rate
        self.models: list = []
        self.horizon = 0

    def _make_features(self, series: np.ndarray, lags=(1, 2, 3, 6, 12)):
        X, y = [], []
        max_lag = max(lags)
        for i in range(max_lag, len(series)):
            row = [series[i - l] for l in lags]
            row += [np.mean(series[max(0, i-3):i]),
                    np.mean(series[max(0, i-6):i]),
                    np.std(series[max(0, i-6):i]) if i >= 6 else 0.0,
                    i]  # trend index
            X.append(row)
            y.append(series[i])
        return np.array(X, dtype=float), np.array(y, dtype=float)

    def fit(self, train: pd.Series) -> None:
        arr = train.values.astype(float)
        X, y = self._make_features(arr)
        if len(X) < 5:
            self.models = []
            return
        self.models = []
        for _ in range(1):  # single multi-step model
            m = lgb.LGBMRegressor(
                n_estimators=self.n_estimators,
                num_leaves=self.num_leaves,
                learning_rate=self.learning_rate,
                random_state=42,
                verbose=-1,
            )
            m.fit(X, y)
            self.models.append(m)
        self._last_arr = arr

    def predict(self, train: pd.Series, horizon: int) -> np.ndarray:
        if not self.models:
            return np.full(horizon, train.mean(), dtype=float)
        arr = self._last_arr.copy()
        preds = []
        lags = (1, 2, 3, 6, 12)
        max_lag = max(lags)
        for step in range(horizon):
            row = [arr[-(l)] for l in lags]
            row += [np.mean(arr[-3:]), np.mean(arr[-6:]),
                    np.std(arr[-6:]) if len(arr) >= 6 else 0.0,
                    len(arr) + step]
            p = float(self.models[0].predict([row])[0])
            preds.append(p)
            arr = np.append(arr, p)
        return np.array(preds, dtype=float)


class SeasonalNaiveAdapter(BaseAdapter):
    """Seasonal Naïve: repeats the last observed seasonal cycle.
    Strong baseline for monthly data with period=12.
    Included as a reference point — any model should beat this."""

    def __init__(self, period: int = 12):
        self.period = period
        self._last_season: np.ndarray = np.array([])

    def fit(self, train: pd.Series) -> None:
        arr = train.values.astype(float)
        self._last_season = arr[-self.period:] if len(arr) >= self.period else arr

    def predict(self, train: pd.Series, horizon: int) -> np.ndarray:
        if len(self._last_season) == 0:
            return np.full(horizon, float(train.mean()), dtype=float)
        preds = []
        for i in range(horizon):
            preds.append(float(self._last_season[i % len(self._last_season)]))
        return np.array(preds, dtype=float)


class ChronosAdapter(BaseAdapter):
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.forecaster = ChronosForecaster(cfg)
        self.series_name = None

    def fit(self, train: pd.Series) -> None:
        self.series_name = train.name or "series"

    def predict(self, train: pd.Series, horizon: int) -> np.ndarray:
        df = train.to_frame(name=self.series_name)
        pred = self.forecaster.forecast_multiple_series(df, horizons=[horizon])
        hkey = f"{horizon}m"
        payload = pred[self.series_name][hkey]
        mean = payload.get("mean", payload.get("p50", []))
        return np.asarray(mean, dtype=float)


class HybridAdapter(BaseAdapter):
    def __init__(self, cfg: Config, branch: str):
        self.cfg = cfg
        self.branch = branch
        self.corrector = DualHybridCorrector(cfg)
        self.chronos_forecaster = ChronosForecaster(cfg)
        self.train_df = None
        self.series_name = None
        self.cached = {}

    def fit(self, train: pd.Series) -> None:
        self.series_name = train.name or "series"
        self.train_df = train.to_frame(name=self.series_name)

    def predict(self, train: pd.Series, horizon: int) -> np.ndarray:
        if horizon not in self.cached:
            base = self.chronos_forecaster.forecast_multiple_series(self.train_df, [horizon])
            res = self.corrector.run_hybrid_correction(
                train_data=self.train_df,
                chronos_forecasts=base,
                chronos_forecaster=self.chronos_forecaster,
            )
            branch_key = "branch_a" if self.branch == "arima" else "branch_b"
            hkey = f"{horizon}m"
            self.cached[horizon] = np.asarray(res[branch_key][self.series_name][hkey]["mean"], dtype=float)
        return self.cached[horizon]


def _build_cfg(base_cfg: Config, model_name: str, horizon: int) -> Config:
    cfg = replace(base_cfg)
    cfg.model = replace(base_cfg.model)
    cfg.hybrid = replace(base_cfg.hybrid)
    cfg.model.horizons = [horizon]

    if model_name == "chronos-small":
        cfg.model.chronos_model = "amazon/chronos-t5-small"
    elif model_name == "chronos-base":
        cfg.model.chronos_model = "amazon/chronos-t5-base"
    elif model_name in ("chronos-large", "chronos-arima-hybrid", "chronos-xgboost-hybrid"):
        cfg.model.chronos_model = "amazon/chronos-t5-large"
    return cfg


def get_model(model_name: str, base_cfg: Config, horizon: int) -> BaseAdapter:
    cfg = _build_cfg(base_cfg, model_name, horizon)

    if model_name == "arima":
        return ForecasterAdapter(ARIMAForecaster(max_p=cfg.model.arima_max_order, max_q=cfg.model.arima_max_order))
    if model_name == "prophet":
        return ForecasterAdapter(ProphetForecaster())
    if model_name == "xgboost":
        return ForecasterAdapter(XGBoostForecaster(n_estimators=cfg.model.xgboost_estimators))
    if model_name == "lightgbm":
        return LightGBMAdapter(n_estimators=200, num_leaves=63, learning_rate=0.05)
    if model_name == "lstm":
        return ForecasterAdapter(LSTMForecaster(hidden_size=cfg.model.lstm_units, num_layers=cfg.model.lstm_layers))
    if model_name == "transformer":
        return ForecasterAdapter(TransformerForecaster(nhead=cfg.model.transformer_heads))
    if model_name == "ets":
        return ETSAdapter()
    if model_name == "seasonal-naive":
        return SeasonalNaiveAdapter(period=12)
    if model_name in ("chronos-small", "chronos-base", "chronos-large"):
        return ChronosAdapter(cfg)
    if model_name == "chronos-arima-hybrid":
        return HybridAdapter(cfg, branch="arima")
    if model_name == "chronos-xgboost-hybrid":
        return HybridAdapter(cfg, branch="xgboost")
    raise ValueError(f"Unknown model: {model_name}")


class BaseAdapter:
    def fit(self, train: pd.Series) -> None:
        raise NotImplementedError

    def predict(self, train: pd.Series, horizon: int) -> np.ndarray:
        raise NotImplementedError


class ForecasterAdapter(BaseAdapter):
    def __init__(self, forecaster: Any):
        self.f = forecaster

    def fit(self, train: pd.Series) -> None:
        self.f.fit(train)

    def predict(self, train: pd.Series, horizon: int) -> np.ndarray:
        return np.asarray(self.f.forecast(horizon), dtype=float)


class ETSAdapter(BaseAdapter):
    def __init__(self):
        self.model_fit = None

    def fit(self, train: pd.Series) -> None:
        model = ExponentialSmoothing(
            train.astype(float), trend="add", seasonal="add", seasonal_periods=12
        )
        self.model_fit = model.fit(optimized=True)

    def predict(self, train: pd.Series, horizon: int) -> np.ndarray:
        return np.asarray(self.model_fit.forecast(horizon), dtype=float)


class ChronosAdapter(BaseAdapter):
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.forecaster = ChronosForecaster(cfg)
        self.series_name = None

    def fit(self, train: pd.Series) -> None:
        self.series_name = train.name or "series"

    def predict(self, train: pd.Series, horizon: int) -> np.ndarray:
        df = train.to_frame(name=self.series_name)
        pred = self.forecaster.forecast_multiple_series(df, horizons=[horizon])
        hkey = f"{horizon}m"
        payload = pred[self.series_name][hkey]
        mean = payload.get("mean", payload.get("p50", []))
        return np.asarray(mean, dtype=float)


class HybridAdapter(BaseAdapter):
    def __init__(self, cfg: Config, branch: str):
        self.cfg = cfg
        self.branch = branch
        self.corrector = DualHybridCorrector(cfg)
        self.chronos_forecaster = ChronosForecaster(cfg)
        self.train_df = None
        self.series_name = None
        self.cached = {}

    def fit(self, train: pd.Series) -> None:
        self.series_name = train.name or "series"
        self.train_df = train.to_frame(name=self.series_name)

    def predict(self, train: pd.Series, horizon: int) -> np.ndarray:
        if horizon not in self.cached:
            base = self.chronos_forecaster.forecast_multiple_series(self.train_df, [horizon])
            res = self.corrector.run_hybrid_correction(
                train_data=self.train_df,
                chronos_forecasts=base,
                chronos_forecaster=self.chronos_forecaster,
            )
            branch_key = "branch_a" if self.branch == "arima" else "branch_b"
            hkey = f"{horizon}m"
            self.cached[horizon] = np.asarray(res[branch_key][self.series_name][hkey]["mean"], dtype=float)
        return self.cached[horizon]


def _build_cfg(base_cfg: Config, model_name: str, horizon: int) -> Config:
    cfg = replace(base_cfg)
    cfg.model = replace(base_cfg.model)
    cfg.hybrid = replace(base_cfg.hybrid)
    cfg.model.horizons = [horizon]

    if model_name == "chronos-small":
        cfg.model.chronos_model = "amazon/chronos-t5-small"
    elif model_name == "chronos-base":
        cfg.model.chronos_model = "amazon/chronos-t5-base"
    elif model_name in ("chronos-large", "chronos-arima-hybrid", "chronos-xgboost-hybrid"):
        cfg.model.chronos_model = "amazon/chronos-t5-large"
    return cfg


def get_model(model_name: str, base_cfg: Config, horizon: int) -> BaseAdapter:
    cfg = _build_cfg(base_cfg, model_name, horizon)

    if model_name == "arima":
        return ForecasterAdapter(ARIMAForecaster(max_p=cfg.model.arima_max_order, max_q=cfg.model.arima_max_order))
    if model_name == "prophet":
        return ForecasterAdapter(ProphetForecaster())
    if model_name == "xgboost":
        return ForecasterAdapter(XGBoostForecaster(n_estimators=cfg.model.xgboost_estimators))
    if model_name == "lstm":
        return ForecasterAdapter(LSTMForecaster(hidden_size=cfg.model.lstm_units, num_layers=cfg.model.lstm_layers))
    if model_name == "transformer":
        return ForecasterAdapter(TransformerForecaster(nhead=cfg.model.transformer_heads))
    if model_name == "ets":
        return ETSAdapter()
    if model_name in ("chronos-small", "chronos-base", "chronos-large"):
        return ChronosAdapter(cfg)
    if model_name == "chronos-arima-hybrid":
        return HybridAdapter(cfg, branch="arima")
    if model_name == "chronos-xgboost-hybrid":
        return HybridAdapter(cfg, branch="xgboost")
    if model_name == "lightgbm":
        raise NotImplementedError("LightGBM wrapper not yet implemented in this scaffold.")
    raise ValueError(f"Unknown model: {model_name}")
