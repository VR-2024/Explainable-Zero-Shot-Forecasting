"""Dual hybrid residual correction: Chronos+ARIMA and Chronos+XGBoost."""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
import logging
from pathlib import Path

# Statistical models
from statsmodels.tsa.arima.model import ARIMA
import pmdarima as pm

# ML models
import xgboost as xgb
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# SHAP for XAI
try:
    import shap
    SHAP_AVAILABLE = True
except ImportError:
    SHAP_AVAILABLE = False

logger = logging.getLogger(__name__)

class ResidualExtractor:
    """Extracts residuals from Chronos base forecasts."""
    
    def __init__(self):
        self.residuals = {}
    
    def compute_residuals(self, actual: pd.Series, 
                         chronos_forecast: np.ndarray) -> pd.Series:
        """
        Compute residuals: r_t = y_t - ŷ_Chronos_t
        
        Args:
            actual: Actual time series values
            chronos_forecast: Chronos base forecasts
            
        Returns:
            Residual series
        """
        # Ensure same length
        min_len = min(len(actual), len(chronos_forecast))
        actual_aligned = actual.iloc[:min_len]
        forecast_aligned = chronos_forecast[:min_len]
        
        # Compute residuals
        residuals = actual_aligned.values - forecast_aligned
        
        # Create series with same index
        residual_series = pd.Series(
            residuals, 
            index=actual_aligned.index,
            name=f"{actual.name}_residuals"
        )
        
        return residual_series
    
    def extract_all_residuals(
        self,
        train_data: pd.DataFrame,
        chronos_forecaster: Any,
        max_lag: int,
        num_samples: int = 2,
    ) -> Tuple[Dict[str, pd.Series], Dict[str, np.ndarray]]:
        """
        Extract residuals for all series using Chronos multi-step forecasts.

        Practical compromise for this repo:
        - We forecast the training tail starting from the first `max_lag` points
          using Chronos with `prediction_length = (len(series) - max_lag)`.
        - Residuals are then computed as: residual[t] = y[t] - yhat[t]
          for t in [max_lag, ..., len(series)-1].

        Returns:
            residuals: series_name -> residual Series aligned to train_data index
            chronos_forecasts: series_name -> mean forecast tail array aligned to residuals[max_lag:]
        """
        logger.info("Extracting residuals from Chronos forecasts (hybrid training)")

        residuals: Dict[str, pd.Series] = {}
        chronos_forecasts: Dict[str, np.ndarray] = {}

        for series_name in train_data.columns:
            series = train_data[series_name]
            series_len = len(series)

            residual_series = pd.Series(
                np.nan,
                index=series.index,
                name=f"{series_name}_residuals",
            )

            # Not enough history to build features.
            if series_len <= max_lag or max_lag <= 0:
                residual_series[:] = 0.0
                residuals[series_name] = residual_series
                chronos_forecasts[series_name] = np.zeros(0, dtype=float)
                continue

            context = series.iloc[:max_lag]
            horizon_len = series_len - max_lag

            chronos_pred = chronos_forecaster.forecast_series(
                context,
                horizon_len,
                num_samples=num_samples,
            )
            mean_forecast = np.array(chronos_pred["mean"], dtype=float)

            # Align to the tail segment [max_lag:]
            residual_series.iloc[max_lag:] = series.iloc[max_lag:] - mean_forecast
            residuals[series_name] = residual_series
            chronos_forecasts[series_name] = mean_forecast

        self.residuals = residuals
        return residuals, chronos_forecasts

class ARIMAResidualCorrector:
    """Branch A: Chronos + ARIMA residual correction."""
    
    def __init__(self, config):
        self.config = config
        self.models = {}
        self.fitted_models = {}
    
    def fit_residual_model(self, residuals: pd.Series) -> Any:
        """
        Fit ARIMA model to residual series.
        
        Args:
            residuals: Residual time series
            
        Returns:
            Fitted ARIMA model
        """
        logger.debug(f"Fitting ARIMA to residuals: {residuals.name}")
        
        try:
            # Use auto-ARIMA for automatic order selection
            model = pm.auto_arima(
                residuals.dropna(),
                start_p=0, start_q=0,
                max_p=5, max_q=5, max_d=2,
                seasonal=True, m=12,
                stepwise=True,
                suppress_warnings=True,
                error_action='ignore',
                trace=False
            )
            
            logger.debug(f"ARIMA residual model fitted with order: {model.order}")
            return model
            
        except Exception as e:
            logger.error(f"Error fitting ARIMA residual model: {e}")
            # Fallback to simple ARIMA(1,1,1)
            try:
                from statsmodels.tsa.arima.model import ARIMA
                fallback_model = ARIMA(residuals.dropna(), order=(1, 1, 1)).fit()
                logger.debug("Fitted fallback ARIMA(1,1,1) residual model")
                return fallback_model
            except Exception as e2:
                logger.error(f"Fallback ARIMA residual model also failed: {e2}")
                return None
    
    def forecast_residuals(self, model: Any, horizon: int) -> np.ndarray:
        """
        Forecast residual corrections using fitted ARIMA model.
        
        Args:
            model: Fitted ARIMA model
            horizon: Forecast horizon
            
        Returns:
            Residual correction forecasts
        """
        if model is None:
            return np.zeros(horizon)
        
        try:
            if hasattr(model, 'predict'):  # pmdarima model
                residual_forecast = model.predict(n_periods=horizon)
            else:  # statsmodels model
                residual_forecast = model.forecast(steps=horizon)
            
            return np.array(residual_forecast)
            
        except Exception as e:
            logger.error(f"Error forecasting residuals with ARIMA: {e}")
            return np.zeros(horizon)
    
    def fit_all_residual_models(self, residuals: Dict[str, pd.Series]) -> None:
        """Fit ARIMA models to all residual series."""
        logger.info("Fitting ARIMA models to residuals")
        
        for series_name, residual_series in residuals.items():
            model = self.fit_residual_model(residual_series)
            self.fitted_models[series_name] = model
    
    def correct_forecasts(self, chronos_forecasts: Dict[str, Dict],
                         horizons: List[int]) -> Dict[str, Dict]:
        """
        Apply ARIMA residual corrections to Chronos forecasts.
        
        Args:
            chronos_forecasts: Base Chronos forecasts
            horizons: Forecast horizons
            
        Returns:
            Corrected forecasts
        """
        logger.info("Applying ARIMA residual corrections")
        
        corrected_forecasts = {}
        
        for series_name, series_forecasts in chronos_forecasts.items():
            if series_name not in self.fitted_models:
                logger.warning(f"No residual model for {series_name}, using base forecast")
                corrected_forecasts[series_name] = series_forecasts
                continue
            
            model = self.fitted_models[series_name]
            corrected_series = {}
            
            for horizon_key, forecast_data in series_forecasts.items():
                horizon = int(horizon_key.replace('m', ''))
                
                # Get residual correction
                residual_correction = self.forecast_residuals(model, horizon)
                
                # Apply correction to mean forecast
                base_forecast = forecast_data['mean']
                corrected_forecast = base_forecast + residual_correction
                
                # Store corrected forecast
                corrected_series[horizon_key] = {
                    'mean': corrected_forecast,
                    'base_forecast': base_forecast,
                    'residual_correction': residual_correction,
                    'p10': forecast_data.get('p10', corrected_forecast),
                    'p50': forecast_data.get('p50', corrected_forecast),
                    'p90': forecast_data.get('p90', corrected_forecast)
                }
            
            corrected_forecasts[series_name] = corrected_series
        
        return corrected_forecasts

class XGBoostResidualCorrector:
    """Branch B: Chronos + XGBoost residual correction with SHAP."""
    
    def __init__(self, config):
        self.config = config
        self.lag_features = config.hybrid.lag_features
        self.trend_window = config.hybrid.trend_window
        self.models = {}
        self.shap_explainers = {}
        self.shap_values = {}
    
    def create_features(self, series: pd.Series, 
                       chronos_forecast: np.ndarray) -> Tuple[np.ndarray, List[str]]:
        """
        Create feature matrix for XGBoost residual modeling.
        
        Features:
        1. Chronos base forecast
        2. Lag features (1, 2, 7, 14)
        3. Trend slope (30-day)
        
        Args:
            series: Original time series
            chronos_forecast: Chronos base forecasts
            
        Returns:
            Tuple of (feature_matrix, feature_names)
        """
        features = []
        feature_names = ['chronos_forecast']
        
        # Add lag feature names
        for lag in self.lag_features:
            feature_names.append(f'lag_{lag}')
        feature_names.append('trend_slope')
        
        max_lag = max(self.lag_features + [self.trend_window])
        
        for i in range(max_lag, len(series)):
            if i - max_lag >= len(chronos_forecast):
                break
            
            feature_row = []
            
            # Chronos forecast feature
            chronos_idx = i - max_lag
            if chronos_idx < len(chronos_forecast):
                feature_row.append(chronos_forecast[chronos_idx])
            else:
                feature_row.append(0.0)
            
            # Lag features
            for lag in self.lag_features:
                if i - lag >= 0:
                    feature_row.append(series.iloc[i - lag])
                else:
                    feature_row.append(0.0)
            
            # Trend slope feature
            if i >= self.trend_window:
                recent_values = series.iloc[i - self.trend_window:i].values
                if len(recent_values) > 1:
                    x_trend = np.arange(len(recent_values))
                    try:
                        trend_slope = np.polyfit(x_trend, recent_values, 1)[0]
                    except:
                        trend_slope = 0.0
                else:
                    trend_slope = 0.0
            else:
                trend_slope = 0.0
            
            feature_row.append(trend_slope)
            features.append(feature_row)
        
        return np.array(features), feature_names
    
    def fit_residual_model(self, residuals: pd.Series, 
                          original_series: pd.Series,
                          chronos_forecast: np.ndarray) -> Tuple[Any, Any]:
        """
        Fit XGBoost model to residuals with cross-validation.
        
        Args:
            residuals: Residual time series
            original_series: Original time series for feature creation
            chronos_forecast: Chronos base forecasts
            
        Returns:
            Tuple of (fitted_model, shap_explainer)
        """
        logger.debug(f"Fitting XGBoost to residuals: {residuals.name}")
        
        try:
            # Create features
            X, feature_names = self.create_features(original_series, chronos_forecast)
            
            # Align residuals with features
            max_lag = max(self.lag_features + [self.trend_window])
            y = residuals.iloc[max_lag:max_lag + len(X)].values
            
            if len(X) == 0 or len(y) == 0:
                logger.warning("Not enough data for XGBoost residual model")
                return None, None
            
            # Ensure X and y have same length
            min_len = min(len(X), len(y))
            X = X[:min_len]
            y = y[:min_len]
            
            # Time series cross-validation
            tscv = TimeSeriesSplit(n_splits=5)
            
            # Initialize XGBoost model
            model = xgb.XGBRegressor(
                n_estimators=self.config.hybrid.xgb_n_estimators,
                max_depth=self.config.hybrid.xgb_max_depth,
                learning_rate=self.config.hybrid.xgb_learning_rate,
                subsample=self.config.hybrid.xgb_subsample,
                random_state=42
            )
            
            # Fit model
            model.fit(X, y)
            
            # Create SHAP explainer
            shap_explainer = None
            if SHAP_AVAILABLE:
                try:
                    shap_explainer = shap.TreeExplainer(model)
                    logger.debug("SHAP explainer created for XGBoost residual model")
                except Exception as e:
                    logger.warning(f"Could not create SHAP explainer: {e}")
            
            logger.debug("XGBoost residual model fitted successfully")
            return model, shap_explainer
            
        except Exception as e:
            logger.error(f"Error fitting XGBoost residual model: {e}")
            return None, None
    
    def forecast_residuals(self, model: Any, 
                          last_values: pd.Series,
                          chronos_forecast: np.ndarray,
                          horizon: int) -> Tuple[np.ndarray, Optional[np.ndarray]]:
        """
        Forecast residual corrections using XGBoost.
        
        Args:
            model: Fitted XGBoost model
            last_values: Last values from training series
            chronos_forecast: Chronos forecasts for correction
            horizon: Forecast horizon
            
        Returns:
            Tuple of (residual_corrections, shap_values)
        """
        if model is None:
            return np.zeros(horizon), None
        
        try:
            corrections = []
            shap_values_list = []
            current_values = last_values.copy()
            
            for i in range(horizon):
                # Create features for next prediction
                features = []
                
                # Chronos forecast feature
                if i < len(chronos_forecast):
                    features.append(chronos_forecast[i])
                else:
                    features.append(0.0)
                
                # Lag features
                for lag in self.lag_features:
                    if len(current_values) >= lag:
                        features.append(current_values.iloc[-lag])
                    else:
                        features.append(0.0)
                
                # Trend slope feature
                if len(current_values) >= self.trend_window:
                    recent_values = current_values.iloc[-self.trend_window:].values
                    x_trend = np.arange(len(recent_values))
                    try:
                        trend_slope = np.polyfit(x_trend, recent_values, 1)[0]
                    except:
                        trend_slope = 0.0
                else:
                    trend_slope = 0.0
                
                features.append(trend_slope)
                
                # Predict residual correction
                X_next = np.array([features])
                correction = model.predict(X_next)[0]
                corrections.append(correction)
                
                # Calculate SHAP values if explainer available
                if (self.shap_explainers.get(current_values.name) is not None and 
                    SHAP_AVAILABLE):
                    try:
                        explainer = self.shap_explainers[current_values.name]
                        shap_vals = explainer.shap_values(X_next)
                        shap_values_list.append(shap_vals[0])
                    except Exception as e:
                        logger.debug(f"SHAP calculation failed: {e}")
                        shap_values_list.append(np.zeros(len(features)))
                
                # Update current values (assuming corrected forecast)
                if i < len(chronos_forecast):
                    next_value = chronos_forecast[i] + correction
                    next_index = current_values.index[-1] + pd.DateOffset(months=1)
                    current_values = pd.concat([
                        current_values,
                        pd.Series([next_value], index=[next_index])
                    ])
            
            shap_array = np.array(shap_values_list) if shap_values_list else None
            
            return np.array(corrections), shap_array
            
        except Exception as e:
            logger.error(f"Error forecasting residuals with XGBoost: {e}")
            return np.zeros(horizon), None
    
    def fit_all_residual_models(
        self,
        residuals: Dict[str, pd.Series],
        original_data: pd.DataFrame,
        chronos_forecasts: Dict[str, np.ndarray],
    ) -> None:
        """Fit XGBoost models to all residual series."""
        logger.info("Fitting XGBoost residual models (with Chronos-based feature inputs)")

        for series_name, residual_series in residuals.items():
            if series_name not in original_data.columns:
                continue

            chronos_tail = chronos_forecasts.get(series_name)
            if chronos_tail is None:
                logger.warning(f"No Chronos tail forecasts found for {series_name}; skipping XGBoost residual model")
                continue

            model, explainer = self.fit_residual_model(
                residual_series,
                original_data[series_name],
                chronos_tail,
            )

            self.models[series_name] = model
            if explainer is not None:
                self.shap_explainers[series_name] = explainer
    
    def correct_forecasts(self, chronos_forecasts: Dict[str, Dict],
                         original_data: pd.DataFrame,
                         horizons: List[int]) -> Dict[str, Dict]:
        """
        Apply XGBoost residual corrections to Chronos forecasts.
        
        Args:
            chronos_forecasts: Base Chronos forecasts
            original_data: Original training data for feature creation
            horizons: Forecast horizons
            
        Returns:
            Corrected forecasts with SHAP values
        """
        logger.info("Applying XGBoost residual corrections")
        
        corrected_forecasts = {}
        
        for series_name, series_forecasts in chronos_forecasts.items():
            if series_name not in self.models or series_name not in original_data.columns:
                logger.warning(f"No XGBoost residual model for {series_name}")
                corrected_forecasts[series_name] = series_forecasts
                continue
            
            model = self.models[series_name]
            last_values = original_data[series_name].iloc[-50:]  # Last 50 values for context
            corrected_series = {}
            
            for horizon_key, forecast_data in series_forecasts.items():
                horizon = int(horizon_key.replace('m', ''))
                
                # Get base forecast
                base_forecast = forecast_data['mean']
                
                # Get residual correction and SHAP values
                residual_correction, shap_values = self.forecast_residuals(
                    model, last_values, base_forecast, horizon
                )
                
                # Apply correction
                corrected_forecast = base_forecast + residual_correction
                
                # Store results
                corrected_series[horizon_key] = {
                    'mean': corrected_forecast,
                    'base_forecast': base_forecast,
                    'residual_correction': residual_correction,
                    'shap_values': shap_values.tolist() if shap_values is not None else None,
                    'p10': forecast_data.get('p10', corrected_forecast),
                    'p50': forecast_data.get('p50', corrected_forecast),
                    'p90': forecast_data.get('p90', corrected_forecast)
                }
            
            corrected_forecasts[series_name] = corrected_series
        
        return corrected_forecasts

class DualHybridCorrector:
    """Main class orchestrating both ARIMA and XGBoost residual correction."""
    
    def __init__(self, config):
        self.config = config
        self.residual_extractor = ResidualExtractor()
        self.arima_corrector = ARIMAResidualCorrector(config)
        self.xgboost_corrector = XGBoostResidualCorrector(config)
        
        self.results = {
            'branch_a': {},  # Chronos + ARIMA
            'branch_b': {},  # Chronos + XGBoost (primary)
            'residuals': {}
        }
    
    def run_hybrid_correction(self, train_data: pd.DataFrame,
                             chronos_forecasts: Dict[str, Dict],
                             chronos_forecaster: Any = None) -> Dict[str, Any]:
        """
        Run complete dual hybrid residual correction pipeline.
        
        Args:
            train_data: Training data
            chronos_forecasts: Base Chronos forecasts
            chronos_forecaster: Chronos forecaster instance used to compute in-sample residuals
            
        Returns:
            Dictionary with both branch results
        """
        logger.info("Starting dual hybrid residual correction")
        
        # Step 1: Extract residuals
        max_lag = max(self.config.hybrid.lag_features + [self.config.hybrid.trend_window])
        if chronos_forecaster is None:
            raise ValueError("chronos_forecaster is required for real residual extraction")

        residuals, chronos_tail_forecasts = self.residual_extractor.extract_all_residuals(
            train_data=train_data,
            chronos_forecaster=chronos_forecaster,
            max_lag=max_lag,
            num_samples=self.config.hybrid.residual_backtest_num_samples,
        )

        self.results["residuals"] = residuals
        
        # Step 2: Fit residual models
        logger.info("Fitting Branch A (ARIMA) residual models")
        self.arima_corrector.fit_all_residual_models(residuals)
        
        logger.info("Fitting Branch B (XGBoost) residual models")
        self.xgboost_corrector.fit_all_residual_models(
            residuals=residuals,
            original_data=train_data,
            chronos_forecasts=chronos_tail_forecasts,
        )
        
        # Step 3: Apply corrections
        logger.info("Applying Branch A corrections")
        branch_a_results = self.arima_corrector.correct_forecasts(
            chronos_forecasts, self.config.model.horizons
        )
        
        logger.info("Applying Branch B corrections")
        branch_b_results = self.xgboost_corrector.correct_forecasts(
            chronos_forecasts, train_data, self.config.model.horizons
        )
        
        # Store results
        self.results['branch_a'] = branch_a_results
        self.results['branch_b'] = branch_b_results
        
        logger.info("Dual hybrid residual correction completed")
        
        return self.results
    
    def evaluate_corrections(self, test_data: pd.DataFrame) -> Dict[str, Dict]:
        """
        Evaluate both correction branches against test data.
        
        Args:
            test_data: Test data for evaluation
            
        Returns:
            Evaluation results for both branches
        """
        logger.info("Evaluating hybrid corrections")
        
        evaluation_results = {
            'branch_a': {},
            'branch_b': {}
        }
        
        for branch_name, branch_results in [('branch_a', self.results['branch_a']),
                                           ('branch_b', self.results['branch_b'])]:
            
            branch_eval = {}
            
            for series_name, series_forecasts in branch_results.items():
                if series_name not in test_data.columns:
                    continue
                
                test_series = test_data[series_name]
                series_eval = {}
                
                for horizon_key, forecast_data in series_forecasts.items():
                    horizon = int(horizon_key.replace('m', ''))
                    
                    if len(test_series) >= horizon:
                        # Get actual and predicted values
                        actual = test_series.iloc[:horizon].values
                        predicted = forecast_data['mean']
                        
                        # Calculate metrics
                        mask = ~(np.isnan(actual) | np.isnan(predicted))
                        if mask.any():
                            actual_clean = actual[mask]
                            predicted_clean = predicted[mask]
                            
                            metrics = {
                                'MAE': mean_absolute_error(actual_clean, predicted_clean),
                                'RMSE': np.sqrt(mean_squared_error(actual_clean, predicted_clean)),
                                'R2': r2_score(actual_clean, predicted_clean) if len(actual_clean) > 1 else np.nan
                            }
                            
                            # MAPE
                            mape_mask = actual_clean != 0
                            if mape_mask.any():
                                mape = np.mean(np.abs((actual_clean[mape_mask] - predicted_clean[mape_mask]) / 
                                                     actual_clean[mape_mask])) * 100
                                metrics['MAPE'] = mape
                            else:
                                metrics['MAPE'] = np.nan
                        else:
                            metrics = {metric: np.nan for metric in ['MAE', 'RMSE', 'MAPE', 'R2']}
                        
                        series_eval[horizon_key] = {
                            'metrics': metrics,
                            'actual': actual.tolist(),
                            'predicted': predicted.tolist()
                        }
                
                branch_eval[series_name] = series_eval
            
            evaluation_results[branch_name] = branch_eval
        
        return evaluation_results
    
    def save_results(self, output_dir: str) -> None:
        """Save hybrid correction results."""
        import json
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Save branch results
        for branch_name in ['branch_a', 'branch_b']:
            branch_data = self.results[branch_name]
            
            # Convert numpy arrays to lists for JSON serialization
            json_data = {}
            for series_name, series_data in branch_data.items():
                json_data[series_name] = {}
                for horizon_key, horizon_data in series_data.items():
                    json_data[series_name][horizon_key] = {}
                    for key, value in horizon_data.items():
                        if isinstance(value, np.ndarray):
                            json_data[series_name][horizon_key][key] = value.tolist()
                        else:
                            json_data[series_name][horizon_key][key] = value
            
            with open(output_path / f"{branch_name}_results.json", 'w') as f:
                json.dump(json_data, f, indent=2)
        
        logger.info(f"Hybrid correction results saved to {output_path}")