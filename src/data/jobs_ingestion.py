"""
AI job postings data ingestion.

Primary goal for this repo: produce a monthly time series used as an AI adoption
proxy signal.

This module supports:
1) Optional CSV input provided by the user
2) Synthetic fallback aligned to major AI milestones (for runnable experiments)
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import List, Optional

import numpy as np
import pandas as pd
import logging


logger = logging.getLogger(__name__)


@dataclass
class JobsConfig:
    """Configuration for job ingestion."""

    series_names: List[str]
    start_date: str  # YYYY-MM-DD
    end_date: str  # YYYY-MM-DD


class AIJobsIngester:
    """Fetches AI job postings time series with caching and synthetic fallback."""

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

    def get_jobs_data(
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
        cache_key = f"jobs_{safe_series}_{start_date}_{end_date}"
        cache_file = self.cache_dir / f"{cache_key}.csv"

        if use_cache and cache_file.exists():
            logger.info(f"Loading cached AI jobs data from {cache_file}")
            return pd.read_csv(cache_file, index_col=0, parse_dates=True)

        # 1) Optional CSV input for real data
        if csv_path and Path(csv_path).exists():
            logger.info(f"Loading AI jobs data from CSV: {csv_path}")
            df = self._load_csv(csv_path)
            missing = [c for c in series_names if c not in df.columns]
            if missing:
                raise ValueError(f"Jobs CSV missing columns: {missing}")
            df = df.loc[pd.to_datetime(start_date) : pd.to_datetime(end_date), series_names]
            df = df.copy()
            df.index = pd.to_datetime(df.index)
            df.to_csv(cache_file)
            return df

        # 2) Synthetic fallback
        logger.warning("AI jobs API/CSV unavailable; generating synthetic jobs data")
        df = self._generate_synthetic_jobs(series_names, start_date, end_date)
        df.to_csv(cache_file)
        return df

    def _load_csv(self, csv_path: str) -> pd.DataFrame:
        df = pd.read_csv(csv_path)
        if "date" in df.columns:
            df["date"] = pd.to_datetime(df["date"])
            df = df.set_index("date")
        else:
            first_col = df.columns[0]
            df[first_col] = pd.to_datetime(df[first_col])
            df = df.set_index(first_col)
        df = df.sort_index()
        return df

    def _generate_synthetic_jobs(
        self,
        series_names: List[str],
        start_date: str,
        end_date: str,
        seed: int = 42,
    ) -> pd.DataFrame:
        rng = np.random.default_rng(seed)

        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
        dates = pd.date_range(start=start_dt, end=end_dt, freq="MS")
        n = len(dates)

        event_dt = datetime(2022, 11, 1)
        event_t = (event_dt - start_dt).days / (end_dt - start_dt).days
        event_t = float(np.clip(event_t, 0.0, 1.0))

        t = np.linspace(0, 1, n)

        def logistic(x: np.ndarray, k: float, x0: float) -> np.ndarray:
            return 1 / (1 + np.exp(-k * (x - x0)))

        data = {}
        for i, name in enumerate(series_names):
            k = 7.5 + i * 0.5
            x0 = event_t + (i - 1.5) * 0.015

            base = 80 + 25 * i
            amplitude = 260 + 60 * i

            # Jobs often show strong post-event lift + seasonality.
            growth = logistic(t, k=k, x0=x0)
            seasonal = 10 * np.sin(2 * np.pi * np.arange(n) / 12 + i * 0.3)

            noise = rng.normal(0, 18 + i * 2.0, size=n)

            if "Research" in name or "research" in name:
                # Research hiring sometimes rises slightly later and can be more volatile.
                series = base + 0.85 * amplitude * logistic(t, k=k, x0=x0 + 0.03) + seasonal + noise * 1.1
            elif "ML" in name or "ml" in name:
                series = base + 0.92 * amplitude * growth + seasonal + noise * 0.95
            elif "NLP" in name or "nlp" in name:
                # NLP can spike strongly around major model releases.
                series = base + 1.05 * amplitude * logistic(t, k=k + 0.2, x0=x0 + 0.01) + seasonal + noise
            elif "Data" in name or "data" in name:
                series = base + 0.8 * amplitude * growth + seasonal + noise * 0.85
            else:
                series = base + amplitude * growth + seasonal + noise

            series = np.maximum(series, 0.0)
            data[name] = series

        return pd.DataFrame(data, index=dates)

