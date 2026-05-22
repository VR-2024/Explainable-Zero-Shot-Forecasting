"""Data preprocessing pipeline for time series data."""

import pandas as pd
import numpy as np
from scipy import interpolate
from scipy.stats import zscore
from sklearn.preprocessing import MinMaxScaler
from statsmodels.tsa.stattools import adfuller
from typing import Tuple, Dict, List, Optional
import logging
from pathlib import Path

logger = logging.getLogger(__name__)

class TimeSeriesPreprocessor:
    """Handles preprocessing of time series data."""
    
    def __init__(self, config):
        self.config = config
        self.scalers = {}
        self.differencing_applied = {}
        
    def spline_smoothing(self, series: pd.Series, 
                        smoothing_factor: float = 0.01) -> pd.Series:
        """
        Apply cubic spline smoothing to reduce noise while preserving trends.
        
        Args:
            series: Input time series
            smoothing_factor: Smoothing parameter (0 = no smoothing, 1 = maximum)
            
        Returns:
            Smoothed time series
        """
        logger.debug(f"Applying spline smoothing with factor {smoothing_factor}")
        
        # Create numeric index for spline fitting
        x = np.arange(len(series))
        y = series.values
        
        # Remove NaN values for spline fitting
        mask = ~np.isnan(y)
        if not mask.any() or mask.sum() < 4:  # Need at least 4 points for cubic spline
            return series
            
        x_clean = x[mask]
        y_clean = y[mask]
        
        # Check if y values are constant
        if np.std(y_clean) == 0:
            return series  # Return original if constant
        
        # Fit cubic spline
        try:
            spline = interpolate.UnivariateSpline(
                x_clean, y_clean, 
                k=min(3, len(x_clean)-1), s=smoothing_factor * len(x_clean)
            )
            
            # Apply to full series
            smoothed = spline(x)
            
            return pd.Series(smoothed, index=series.index, name=series.name)
        except Exception as e:
            logger.warning(f"Spline smoothing failed for {series.name}: {e}")
            return series
    
    def remove_outliers(self, series: pd.Series, 
                       threshold: float = 3.0,
                       window: int = 12) -> pd.Series:
        """
        Remove outliers using rolling Z-score with linear interpolation.
        
        Args:
            series: Input time series
            threshold: Z-score threshold for outlier detection
            window: Rolling window size for Z-score calculation
            
        Returns:
            Series with outliers replaced by interpolated values
        """
        logger.debug(f"Removing outliers with threshold {threshold}")
        
        # Calculate rolling Z-scores
        rolling_mean = series.rolling(window=window, center=True).mean()
        rolling_std = series.rolling(window=window, center=True).std()
        
        safe_rolling_std = rolling_std.replace(0, np.nan)
        z_scores = np.abs((series - rolling_mean) / safe_rolling_std).fillna(0)
        
        # Identify outliers
        outliers = z_scores > threshold
        
        if outliers.sum() > 0:
            logger.info(f"Found {outliers.sum()} outliers in {series.name}")
            
            # Replace outliers with NaN and interpolate
            cleaned = series.copy()
            cleaned[outliers] = np.nan
            cleaned = cleaned.interpolate(method='linear')
            
            return cleaned
        
        return series
    
    def test_stationarity(self, series: pd.Series, 
                         alpha: float = 0.05) -> Tuple[bool, float, Dict]:
        """
        Test for stationarity using Augmented Dickey-Fuller test.
        
        Args:
            series: Input time series
            alpha: Significance level
            
        Returns:
            Tuple of (is_stationary, p_value, test_results)
        """
        # Remove NaN values
        clean_series = series.dropna()
        
        if len(clean_series) < 10:
            logger.warning(f"Series {series.name} too short for stationarity test")
            return False, 1.0, {}
        
        # Check if series is constant
        if clean_series.std() == 0 or clean_series.nunique() == 1:
            logger.warning(f"Series {series.name} is constant, treating as stationary")
            return True, 0.0, {'constant': True}
        
        # Perform ADF test
        try:
            result = adfuller(clean_series, autolag='AIC')
            
            test_results = {
                'adf_statistic': result[0],
                'p_value': result[1],
                'critical_values': result[4],
                'used_lag': result[2],
                'n_obs': result[3]
            }
            
            is_stationary = result[1] < alpha
            
            logger.debug(f"ADF test for {series.name}: p-value={result[1]:.4f}, "
                        f"stationary={is_stationary}")
            
            return is_stationary, result[1], test_results
        except Exception as e:
            logger.warning(f"ADF test failed for {series.name}: {e}, treating as stationary")
            return True, 0.0, {'error': str(e)}
    
    def make_stationary(self, series: pd.Series) -> Tuple[pd.Series, bool]:
        """
        Make series stationary through differencing if needed.
        
        Args:
            series: Input time series
            
        Returns:
            Tuple of (stationary_series, differencing_applied)
        """
        # Test original series
        is_stationary, p_value, _ = self.test_stationarity(series)
        
        if is_stationary:
            logger.debug(f"Series {series.name} already stationary")
            return series, False
        
        # Apply first-order differencing
        logger.info(f"Applying differencing to {series.name}")
        diff_series = series.diff().dropna()

        if len(diff_series) < 10 or diff_series.std() == 0 or diff_series.nunique() <= 1:
            logger.warning(
                f"Skipping differencing for {series.name}: differenced series is too short or constant"
            )
            return series, False
        
        # Test differenced series
        is_stationary_diff, p_value_diff, _ = self.test_stationarity(diff_series)
        
        if is_stationary_diff:
            logger.info(f"Series {series.name} made stationary through differencing")
            return diff_series, True
        else:
            logger.warning(f"Series {series.name} still non-stationary after differencing")
            return diff_series, True  # Return differenced anyway
    
    def scale_data(self, data: pd.DataFrame, 
                   fit_on_train: bool = True,
                   train_end_idx: Optional[int] = None) -> pd.DataFrame:
        """
        Scale data using MinMaxScaler to [0,1] range.
        
        Args:
            data: Input DataFrame
            fit_on_train: Whether to fit scaler only on training data
            train_end_idx: Index to split train/test (if fit_on_train=True)
            
        Returns:
            Scaled DataFrame
        """
        logger.debug("Scaling data with MinMaxScaler")
        
        scaled_data = data.copy()
        
        for column in data.columns:
            if data[column].dropna().nunique() <= 1:
                logger.warning(f"Skipping MinMax scaling for {column}: series is constant or empty")
                scaled_data[column] = 0.0
                continue

            scaler = MinMaxScaler(feature_range=(0, 1))
            
            if fit_on_train and train_end_idx is not None:
                # Fit only on training data
                train_data = data[column][:train_end_idx].values.reshape(-1, 1)
                if len(train_data) == 0 or np.nanstd(train_data) == 0:
                    logger.warning(f"Skipping MinMax scaling for {column}: training window is empty or constant")
                    scaled_data[column] = 0.0
                    continue
                scaler.fit(train_data)
            else:
                # Fit on all data
                scaler.fit(data[column].values.reshape(-1, 1))
            
            # Transform all data
            scaled_values = scaler.transform(data[column].values.reshape(-1, 1))
            scaled_data[column] = scaled_values.flatten()
            
            # Store scaler for inverse transform
            self.scalers[column] = scaler
        
        return scaled_data
    
    def inverse_scale(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Inverse transform scaled data back to original scale.
        
        Args:
            data: Scaled DataFrame
            
        Returns:
            Data in original scale
        """
        inverse_data = data.copy()
        
        for column in data.columns:
            if column in self.scalers:
                scaler = self.scalers[column]
                inverse_values = scaler.inverse_transform(
                    data[column].values.reshape(-1, 1)
                )
                inverse_data[column] = inverse_values.flatten()
        
        return inverse_data
    
    def preprocess_pipeline(self, 
                           trends_df: pd.DataFrame,
                           arxiv_df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, Dict]:
        """
        Complete preprocessing pipeline for both datasets.
        
        Args:
            trends_df: Google Trends data
            arxiv_df: arXiv submission counts
            
        Returns:
            Tuple of (processed_trends, processed_arxiv, metadata)
        """
        logger.info("Starting preprocessing pipeline")
        
        metadata = {
            'preprocessing_steps': [],
            'stationarity_tests': {},
            'outliers_removed': {},
            'differencing_applied': {}
        }
        
        # Process Google Trends data
        processed_trends = trends_df.copy()
        
        # Step 1: Spline smoothing (Trends only)
        logger.info("Applying spline smoothing to Trends data")
        for column in processed_trends.columns:
            processed_trends[column] = self.spline_smoothing(
                processed_trends[column], 
                self.config.data.smoothing_factor
            )
        metadata['preprocessing_steps'].append('spline_smoothing')
        
        # Step 2: Outlier removal (both datasets)
        logger.info("Removing outliers")
        for column in processed_trends.columns:
            original_series = processed_trends[column].copy()
            processed_trends[column] = self.remove_outliers(
                processed_trends[column],
                self.config.data.outlier_threshold
            )
            outliers_count = (original_series != processed_trends[column]).sum()
            metadata['outliers_removed'][f'trends_{column}'] = outliers_count
        
        processed_arxiv = arxiv_df.copy()
        for column in processed_arxiv.columns:
            original_series = processed_arxiv[column].copy()
            processed_arxiv[column] = self.remove_outliers(
                processed_arxiv[column],
                self.config.data.outlier_threshold
            )
            outliers_count = (original_series != processed_arxiv[column]).sum()
            metadata['outliers_removed'][f'arxiv_{column}'] = outliers_count
        
        metadata['preprocessing_steps'].append('outlier_removal')
        
        # Step 3: Stationarity testing and differencing
        logger.info("Testing stationarity and applying differencing if needed")
        
        # Trends data
        for column in processed_trends.columns:
            stationary_series, differencing_applied = self.make_stationary(
                processed_trends[column]
            )
            processed_trends[column] = stationary_series
            metadata['differencing_applied'][f'trends_{column}'] = differencing_applied
            self.differencing_applied[f'trends_{column}'] = differencing_applied
        
        # arXiv data
        for column in processed_arxiv.columns:
            stationary_series, differencing_applied = self.make_stationary(
                processed_arxiv[column]
            )
            processed_arxiv[column] = stationary_series
            metadata['differencing_applied'][f'arxiv_{column}'] = differencing_applied
            self.differencing_applied[f'arxiv_{column}'] = differencing_applied
        
        metadata['preprocessing_steps'].append('stationarity_correction')
        
        # Step 4: Align time indices (use intersection)
        logger.info("Aligning time indices")
        common_index = processed_trends.index.intersection(processed_arxiv.index)
        processed_trends = processed_trends.loc[common_index]
        processed_arxiv = processed_arxiv.loc[common_index]
        
        # Step 5: MinMax scaling
        logger.info("Applying MinMax scaling")
        
        # Calculate train/test split index
        test_size = self.config.evaluation.test_size
        train_end_idx = int(len(common_index) * (1 - test_size))
        
        processed_trends = self.scale_data(
            processed_trends, 
            fit_on_train=True,
            train_end_idx=train_end_idx
        )
        processed_arxiv = self.scale_data(
            processed_arxiv,
            fit_on_train=True, 
            train_end_idx=train_end_idx
        )
        
        metadata['preprocessing_steps'].append('minmax_scaling')
        metadata['train_end_idx'] = train_end_idx
        metadata['total_samples'] = len(common_index)
        
        # Save processed data
        processed_dir = Path(self.config.data_dir) / "processed"
        processed_dir.mkdir(parents=True, exist_ok=True)
        
        processed_trends.to_csv(processed_dir / "trends_processed.csv")
        processed_arxiv.to_csv(processed_dir / "arxiv_processed.csv")
        
        # Save metadata
        import json
        with open(processed_dir / "preprocessing_metadata.json", 'w') as f:
            # Convert numpy types to native Python types for JSON serialization
            json_metadata = {}
            for key, value in metadata.items():
                if isinstance(value, dict):
                    json_metadata[key] = {k: int(v) if isinstance(v, (np.integer, np.bool_)) 
                                         else bool(v) if isinstance(v, np.bool_) 
                                         else v for k, v in value.items()}
                else:
                    json_metadata[key] = value
            json.dump(json_metadata, f, indent=2)
        
        logger.info("Preprocessing pipeline completed")
        
        return processed_trends, processed_arxiv, metadata

    def preprocess_sources(
        self,
        sources: Dict[str, pd.DataFrame],
        smoothing_sources: Optional[List[str]] = None,
    ) -> Tuple[pd.DataFrame, Dict]:
        """
        Preprocess multiple proxy sources into a single combined matrix.

        This is used by the full 5-dataset pipeline (Trends, arXiv, GitHub, Funding, Jobs).
        """
        if smoothing_sources is None:
            smoothing_sources = []

        logger.info(f"Starting multi-source preprocessing for: {list(sources.keys())}")

        metadata = {
            "preprocessing_steps": [],
            "stationarity_tests": {},
            "outliers_removed": {},
            "differencing_applied": {},
        }

        processed_sources: Dict[str, pd.DataFrame] = {}

        # 1) Source-wise preprocessing
        for source_name, df in sources.items():
            processed = df.copy()
            processed.index = pd.to_datetime(processed.index)

            # Apply optional spline smoothing only to selected sources.
            if source_name in smoothing_sources:
                logger.info(f"Applying spline smoothing to source '{source_name}'")
                for col in processed.columns:
                    processed[col] = self.spline_smoothing(
                        processed[col],
                        self.config.data.smoothing_factor,
                    )
                metadata["preprocessing_steps"].append(f"{source_name}_spline_smoothing")

            # Outlier removal for each column
            for col in processed.columns:
                original_series = processed[col].copy()
                processed[col] = self.remove_outliers(
                    processed[col],
                    self.config.data.outlier_threshold,
                )
                outliers_count = int((original_series != processed[col]).sum())
                metadata["outliers_removed"][f"{source_name}_{col}"] = outliers_count

            # Stationarity correction for each column
            for col in processed.columns:
                stationary_series, differencing_applied = self.make_stationary(processed[col])
                processed[col] = stationary_series
                metadata["differencing_applied"][f"{source_name}_{col}"] = bool(differencing_applied)
                self.differencing_applied[f"{source_name}_{col}"] = bool(differencing_applied)

            # Prefix columns with source name to avoid accidental collisions.
            processed = processed.rename(columns={col: f"{source_name}__{col}" for col in processed.columns})
            processed_sources[source_name] = processed

        # 2) Align time indices across all sources
        common_index = None
        for df in processed_sources.values():
            common_index = df.index if common_index is None else common_index.intersection(df.index)
        if common_index is None or len(common_index) == 0:
            raise ValueError("No common timestamps after preprocessing across sources.")

        aligned_sources = {k: v.loc[common_index] for k, v in processed_sources.items()}
        combined_df = pd.concat(list(aligned_sources.values()), axis=1)

        # 3) Train/test split index (shared across all sources)
        test_size = self.config.evaluation.test_size
        train_end_idx = int(len(common_index) * (1 - test_size))

        # 4) Scale combined matrix
        scaled_combined = self.scale_data(
            combined_df,
            fit_on_train=True,
            train_end_idx=train_end_idx,
        )

        metadata["preprocessing_steps"].append("multi_source_minmax_scaling")
        metadata["train_end_idx"] = train_end_idx
        metadata["total_samples"] = len(common_index)

        # Save processed combined data
        processed_dir = Path(self.config.data_dir) / "processed"
        processed_dir.mkdir(parents=True, exist_ok=True)

        processed_combined_path = processed_dir / "adoption_proxies_processed.csv"
        scaled_combined.to_csv(processed_combined_path)

        # Save metadata
        import json

        with open(processed_dir / "adoption_proxies_preprocessing_metadata.json", "w") as f:
            json.dump(metadata, f, indent=2)

        logger.info(f"Multi-source preprocessing completed; samples={len(common_index)}")
        return scaled_combined, metadata
