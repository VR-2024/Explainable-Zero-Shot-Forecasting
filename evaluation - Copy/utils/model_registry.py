from dataclasses import replace
from typing import Any

import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing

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
