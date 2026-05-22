"""
AI funding data ingestion.

Primary goal for this repo: produce a monthly time series that can be used as an
AI adoption proxy signal.

Because real funding APIs are often paid/require keys, this module supports:
1) Optional CSV input (user-provided real data)
2) Synthetic fallback (deterministic, event-aligned to major AI milestones)
"""

from __future__ import annotations

import os
import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import numpy as np
import pandas as pd
import logging

logger = logging.getLogger(__name__)


@dataclass
class FundingConfig:
    """Configuration for funding ingestion."""

    series_names: List[str]
    start_date: str  # YYYY-MM-DD
    end_date: str  # YYYY-MM-DD


class AIFundingIngester:
    """Fetches AI funding time series with caching and synthetic fallback."""

    def __init__(self, cache_dir: str = "data/cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _sanitize_cache_component(value: str) -> str:
        """Make cache-key components safe for Windows filenames."""
        safe_chars = []
        for ch in value:
            if ch.isalnum() or ch in "-_.":
                safe_chars.append(ch)
            else:
                safe_chars.append("_")
        return "".join(safe_chars)

    def get_funding_data(
        self,
        series_names: List[str],
        start_date: str,
        end_date: str,
        use_cache: bool = True,
        csv_path: Optional[str] = None,
    ) -> pd.DataFrame:
        """
        Returns:
            DataFrame indexed by month-start dates (freq='MS') with columns in series_names.
        """
        safe_series = "_".join(self._sanitize_cache_component(s) for s in series_names)
        cache_key = f"funding_{safe_series}_{start_date}_{end_date}"
        cache_file = self.cache_dir / f"{cache_key}.csv"

        if use_cache and cache_file.exists():
            logger.info(f"Loading cached AI funding data from {cache_file}")
            return pd.read_csv(cache_file, index_col=0, parse_dates=True)

        # 1) Optional CSV input for real funding data
        if csv_path and Path(csv_path).exists():
            logger.info(f"Loading AI funding data from CSV: {csv_path}")
            df = self._load_csv(csv_path)
            missing = [c for c in series_names if c not in df.columns]
            if missing:
                raise ValueError(f"Funding CSV missing columns: {missing}")

            df = df.loc[pd.to_datetime(start_date) : pd.to_datetime(end_date), series_names]
            df = df.copy()
            df.index = pd.to_datetime(df.index)

            df.to_csv(cache_file)
            return df

        # 2) Synthetic fallback
        logger.warning("AI funding API/CSV unavailable; generating synthetic funding data")
        df = self._generate_synthetic_funding(series_names, start_date, end_date)
        df.to_csv(cache_file)
        return df

    def _load_csv(self, csv_path: str) -> pd.DataFrame:
        df = pd.read_csv(csv_path)
        # Accept either a 'date' column or an index-like first column.
        if "date" in df.columns:
            df["date"] = pd.to_datetime(df["date"])
            df = df.set_index("date")
        else:
            # Assume first column is the date-like index.
            first_col = df.columns[0]
            df[first_col] = pd.to_datetime(df[first_col])
            df = df.set_index(first_col)
        # Ensure monthly frequency (month starts).
        df = df.sort_index()
        return df

    def _generate_synthetic_funding(
        self,
        series_names: List[str],
        start_date: str,
        end_date: str,
        seed: int = 42,
    ) -> pd.DataFrame:
        """
        Generate synthetic funding curves, aligned to a major AI milestone (ChatGPT launch).

        This is meant for end-to-end experimentation and to keep the paper pipeline runnable.
        """
        rng = np.random.default_rng(seed)
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        dates = pd.date_range(start=start_dt, end=end_dt, freq="MS")

        # Event alignment point (approx; used consistently across synthetic proxies)
        event_dt = datetime(2022, 11, 1)

        # Logistic growth helper
        def logistic(x: np.ndarray, k: float, x0: float) -> np.ndarray:
            return 1 / (1 + np.exp(-k * (x - x0)))

        # Convert dates to ordinal-like floats for stable logistic scaling
        t = np.linspace(0, 1, len(dates))
        # Map event_dt into t-space
        event_t = (event_dt - start_dt).days / (end_dt - start_dt).days
        event_t = float(np.clip(event_t, 0.0, 1.0))

        data = {}
        for i, name in enumerate(series_names):
            # Different curves per series: earlier/lower vs later/higher.
            # Keep deterministic ordering and non-negative outputs.
            k = 8 + i * 0.6
            x0 = event_t + (i - 2) * 0.02

            # Baseline level and growth amplitude
            base = 20 + 15 * i
            amplitude = 120 + 40 * i

            growth = logistic(t, k=k, x0=x0)

            seasonal = 5 * np.sin(2 * np.pi * np.arange(len(dates)) / 12 + i)
            noise = rng.normal(0, 8 + i * 2.5, size=len(dates))

            if "Seed" in name or "seed" in name:
                # Seed rounds tend to rise slightly earlier and then level.
                series = base + 0.55 * amplitude * growth + seasonal + noise * 0.7
            elif "Series" in name or "series" in name:
                # Later rounds rise after initial lift.
                series = base + 0.45 * amplitude * logistic(t, k=k, x0=x0 + 0.03) + seasonal + noise * 0.8
            elif "Total" in name or "total" in name or "$" in name:
                # Total funding: strongest growth overall.
                series = base + amplitude * growth + seasonal + noise
            else:
                # Default: generic funding curve.
                series = base + 0.75 * amplitude * growth + seasonal + noise

            series = np.maximum(series, 0.0)
            data[name] = series

        df = pd.DataFrame(data, index=dates)
        return df

