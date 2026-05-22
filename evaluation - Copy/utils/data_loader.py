from dataclasses import replace
from pathlib import Path
from typing import Dict, Tuple, List

import pandas as pd
import yaml

from src.config import Config
from src.data.ingestion import DataIngestionPipeline
from src.data.preprocessing import TimeSeriesPreprocessor


def _load_yaml(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def prepare_processed_matrix(
    dataset_cfg_path: str,
    cache_path: str = "evaluation/results/cache/processed_matrix.csv",
) -> pd.DataFrame:
    cache_file = Path(cache_path)
    if cache_file.exists():
        df = pd.read_csv(cache_file, index_col=0, parse_dates=True)
        return df

    ds_cfg = _load_yaml(dataset_cfg_path)
    cfg = Config()

    cfg.data.trends_keywords = ds_cfg.get("series", cfg.data.trends_keywords)
    data_cfg = ds_cfg.get("data", {})
    cfg.data.trends_timeframe = data_cfg.get("trends_timeframe", cfg.data.trends_timeframe)
    cfg.data.arxiv_start_date = data_cfg.get("arxiv_start_date", cfg.data.arxiv_start_date)
    cfg.data.arxiv_end_date = data_cfg.get("arxiv_end_date", cfg.data.arxiv_end_date)

    ingester = DataIngestionPipeline(cfg)
    preprocessor = TimeSeriesPreprocessor(cfg)

    raw_dfs = ingester.ingest_all_data_extended()
    processed_data, _ = preprocessor.preprocess_sources(raw_dfs, smoothing_sources=["trends"])

    # Align to regular monthly grid for fair model comparison.
    monthly_index = pd.date_range(
        start=processed_data.index.min(),
        end=processed_data.index.max(),
        freq="MS",
    )
    processed_data = processed_data.reindex(monthly_index).interpolate(method="time").ffill().bfill()

    cache_file.parent.mkdir(parents=True, exist_ok=True)
    processed_data.to_csv(cache_file)
    return processed_data


def get_train_test_for_series(
    processed_matrix: pd.DataFrame, series_name: str, horizon: int, dataset_cfg_path: str
) -> Tuple[pd.Series, pd.Series]:
    ds_cfg = _load_yaml(dataset_cfg_path)
    split = ds_cfg.get("split", {})
    train_end = split.get("train_end", "2022-12-31")
    min_train_points = int(split.get("min_train_points", 24))

    matching_cols = [c for c in processed_matrix.columns if c.endswith(series_name) or c == series_name]
    if not matching_cols:
        raise ValueError(f"Series '{series_name}' not found in processed matrix columns.")
    col = matching_cols[0]

    s = processed_matrix[col].dropna()
    train = s.loc[:train_end]
    test = s.loc[train_end:]
    if len(test) > 0:
        test = test.iloc[1:]

    if len(train) < min_train_points:
        raise ValueError(
            f"Series '{series_name}' has only {len(train)} train points; need >= {min_train_points}."
        )
    if len(test) < horizon:
        raise ValueError(f"Series '{series_name}' test length {len(test)} < horizon {horizon}.")

    return train, test
