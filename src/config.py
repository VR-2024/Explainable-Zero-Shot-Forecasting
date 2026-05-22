"""Configuration settings for the AI adoption forecasting pipeline."""

import os
from dataclasses import dataclass
from typing import List, Dict, Any

@dataclass
class DataConfig:
    """Data ingestion and preprocessing configuration."""
    
    # Google Trends keywords (reduced for testing)
    trends_keywords: List[str] = None
    trends_timeframe: str = "2020-01-01 2024-12-31"  # Shorter timeframe for testing
    trends_geo: str = ""  # Worldwide
    
    # arXiv categories
    arxiv_categories: List[str] = None
    arxiv_start_date: str = "2020-01-01"  # Shorter timeframe for testing
    arxiv_end_date: str = "2024-12-31"

    # GitHub AI repository topics (used for repo-creation/search activity proxy)
    github_topics: List[str] = None
    github_start_date: str = "2020-01-01"
    github_end_date: str = "2024-12-31"

    # AI funding (proxy; supports optional user-provided CSV)
    funding_series: List[str] = None
    funding_start_date: str = "2020-01-01"
    funding_end_date: str = "2024-12-31"
    funding_csv_path: str = ""  # optional local CSV path

    # AI job postings (proxy; supports optional user-provided CSV)
    jobs_series: List[str] = None
    jobs_start_date: str = "2020-01-01"
    jobs_end_date: str = "2024-12-31"
    jobs_csv_path: str = ""  # optional local CSV path
    
    # Preprocessing
    outlier_threshold: float = 3.0  # Z-score threshold
    smoothing_factor: float = 0.01  # Spline smoothing
    stationarity_alpha: float = 0.05  # ADF test significance
    
    def __post_init__(self):
        if self.trends_keywords is None:
            self.trends_keywords = [
                'artificial intelligence',
                'machine learning', 
                'ChatGPT'  # Reduced for testing
            ]
        
        if self.arxiv_categories is None:
            self.arxiv_categories = ['cs.AI', 'cs.LG', 'cs.CL']

        if self.github_topics is None:
            self.github_topics = [
                "artificial-intelligence",
                "machine-learning",
                "deep-learning",
                "neural-networks",
                "natural-language-processing",
            ]

        if self.funding_series is None:
            # Use human-readable names; kept as-is for downstream plotting/evaluation.
            self.funding_series = [
                "Total AI funding ($M)",
                "Seed AI funding ($M)",
                "Series A AI funding ($M)",
                "Series B+ AI funding ($M)",
            ]

        if self.jobs_series is None:
            self.jobs_series = [
                "AI/ML job postings",
                "ML engineer job postings",
                "AI research job postings",
                "Data scientist job postings",
                "NLP job postings",
            ]

@dataclass
class ModelConfig:
    """Model configuration for baselines and Chronos."""
    
    # Chronos settings (use smaller model for testing)
    # Options: "amazon/chronos-t5-small", "amazon/chronos-t5-base", "amazon/chronos-t5-large"
    chronos_model: str = "amazon/chronos-t5-small"  # Change to t5-large if GPU available
    chronos_context_length: int = 64  # Reduced for testing
    chronos_num_samples: int = 10  # Reduced for testing
    
    # Forecast horizons (reduced for testing)
    horizons: List[int] = None
    
    # Baseline model hyperparameters (reduced for testing)
    arima_max_order: int = 3  # Reduced
    lstm_units: int = 32  # Reduced
    lstm_layers: int = 1  # Reduced
    transformer_heads: int = 2  # Reduced
    xgboost_estimators: int = 50  # Reduced
    
    def __post_init__(self):
        if self.horizons is None:
            self.horizons = [3, 6]  # Reduced for testing

@dataclass
class HybridConfig:
    """Hybrid residual correction configuration."""
    
    # XGBoost branch features
    lag_features: List[int] = None
    trend_window: int = 30
    
    # XGBoost hyperparameters
    xgb_n_estimators: int = 200
    xgb_max_depth: int = 6
    xgb_learning_rate: float = 0.05
    xgb_subsample: float = 0.8

    # Chronos residual backtesting controls
    # Used to compute in-sample residual patterns for hybrid correction.
    residual_backtest_num_samples: int = 2
    
    def __post_init__(self):
        if self.lag_features is None:
            self.lag_features = [1, 2, 7, 14]

@dataclass
class XAIConfig:
    """Explainable AI configuration."""
    
    # Window-SHAP settings
    shap_window_size: int = 12
    
    # Event attribution
    event_library_path: str = "data/ai_events.json"
    attribution_threshold: float = 0.1  # Minimum SHAP value for attribution
    
    # Visualization
    attention_cmap: str = "viridis"
    shap_plot_type: str = "waterfall"

@dataclass
class EvaluationConfig:
    """Evaluation and testing configuration."""
    
    # Train/test split
    test_size: float = 0.2
    validation_size: float = 0.2  # Of training data
    
    # Cross-validation
    cv_folds: int = 5
    
    # Statistical testing
    dm_test_alpha: float = 0.05  # Diebold-Mariano significance level
    
    # Metrics
    metrics: List[str] = None
    
    def __post_init__(self):
        if self.metrics is None:
            # Journal requirements: MAE, RMSE, MAPE, SMAPE (plus R2 for completeness)
            self.metrics = ['MAE', 'RMSE', 'MAPE', 'SMAPE', 'R2']

@dataclass
class Config:
    """Main configuration class."""
    
    data: DataConfig = None
    model: ModelConfig = None
    hybrid: HybridConfig = None
    xai: XAIConfig = None
    evaluation: EvaluationConfig = None
    
    # Paths
    data_dir: str = "data"
    results_dir: str = "results"
    models_dir: str = "models"
    
    # Hardware
    # Options: "cpu" (no GPU needed), "cuda" (requires NVIDIA GPU), "mps" (Mac M1/M2)
    device: str = "cpu"  # Change to "cuda" if GPU available
    random_seed: int = 42
    
    def __post_init__(self):
        if self.data is None:
            self.data = DataConfig()
        if self.model is None:
            self.model = ModelConfig()
        if self.hybrid is None:
            self.hybrid = HybridConfig()
        if self.xai is None:
            self.xai = XAIConfig()
        if self.evaluation is None:
            self.evaluation = EvaluationConfig()

# Default configuration instance
config = Config()