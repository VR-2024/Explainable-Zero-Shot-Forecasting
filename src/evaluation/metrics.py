"""Evaluation metrics and statistical testing for forecasting models."""

import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Any, Optional
import logging
from pathlib import Path
import json

# Statistical testing
from scipy import stats
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.stattools import adfuller

# Metrics
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# Visualization
import matplotlib.pyplot as plt
import seaborn as sns

try:
    import plotly.graph_objects as go
    import plotly.express as px
    from plotly.subplots import make_subplots
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False

logger = logging.getLogger(__name__)

class ForecastMetrics:
    """Calculate comprehensive forecasting evaluation metrics."""
    
    def __init__(self):
        self.metric_functions = {
            'MAE': self._mae,
            'RMSE': self._rmse,
            'MAPE': self._mape,
            'R2': self._r2,
            'SMAPE': self._smape,
            'MASE': self._mase,
            'Coverage': self._coverage,
            'Interval_Width': self._interval_width
        }
    
    def _mae(self, y_true: np.ndarray, y_pred: np.ndarray, **kwargs) -> float:
        """Mean Absolute Error."""
        mask = ~(np.isnan(y_true) | np.isnan(y_pred))
        if not mask.any():
            return np.nan
        return mean_absolute_error(y_true[mask], y_pred[mask])
    
    def _rmse(self, y_true: np.ndarray, y_pred: np.ndarray, **kwargs) -> float:
        """Root Mean Squared Error."""
        mask = ~(np.isnan(y_true) | np.isnan(y_pred))
        if not mask.any():
            return np.nan
        return np.sqrt(mean_squared_error(y_true[mask], y_pred[mask]))
    
    def _mape(self, y_true: np.ndarray, y_pred: np.ndarray, **kwargs) -> float:
        """Mean Absolute Percentage Error."""
        mask = ~(np.isnan(y_true) | np.isnan(y_pred)) & (y_true != 0)
        if not mask.any():
            return np.nan
        return np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100
    
    def _r2(self, y_true: np.ndarray, y_pred: np.ndarray, **kwargs) -> float:
        """R-squared coefficient of determination."""
        mask = ~(np.isnan(y_true) | np.isnan(y_pred))
        if not mask.any() or len(y_true[mask]) < 2:
            return np.nan
        try:
            return r2_score(y_true[mask], y_pred[mask])
        except:
            return np.nan
    
    def _smape(self, y_true: np.ndarray, y_pred: np.ndarray, **kwargs) -> float:
        """Symmetric Mean Absolute Percentage Error."""
        mask = ~(np.isnan(y_true) | np.isnan(y_pred))
        if not mask.any():
            return np.nan
        
        numerator = np.abs(y_true[mask] - y_pred[mask])
        denominator = (np.abs(y_true[mask]) + np.abs(y_pred[mask])) / 2
        
        # Avoid division by zero
        valid_mask = denominator != 0
        if not valid_mask.any():
            return np.nan
        
        return np.mean(numerator[valid_mask] / denominator[valid_mask]) * 100
    
    def _mase(self, y_true: np.ndarray, y_pred: np.ndarray, 
              y_train: Optional[np.ndarray] = None, **kwargs) -> float:
        """Mean Absolute Scaled Error."""
        mask = ~(np.isnan(y_true) | np.isnan(y_pred))
        if not mask.any():
            return np.nan
        
        mae_forecast = mean_absolute_error(y_true[mask], y_pred[mask])
        
        # Calculate naive forecast MAE (seasonal naive with period=12)
        if y_train is not None and len(y_train) > 12:
            naive_errors = []
            for i in range(12, len(y_train)):
                naive_errors.append(abs(y_train[i] - y_train[i-12]))
            
            if naive_errors:
                mae_naive = np.mean(naive_errors)
                return mae_forecast / mae_naive if mae_naive != 0 else np.nan
        
        return np.nan
    
    def _coverage(self, y_true: np.ndarray, y_pred: np.ndarray,
                  y_lower: Optional[np.ndarray] = None,
                  y_upper: Optional[np.ndarray] = None, **kwargs) -> float:
        """Coverage probability for prediction intervals."""
        if y_lower is None or y_upper is None:
            return np.nan
        
        mask = ~(np.isnan(y_true) | np.isnan(y_lower) | np.isnan(y_upper))
        if not mask.any():
            return np.nan
        
        coverage = np.mean((y_true[mask] >= y_lower[mask]) & (y_true[mask] <= y_upper[mask]))
        return coverage * 100
    
    def _interval_width(self, y_true: np.ndarray, y_pred: np.ndarray,
                       y_lower: Optional[np.ndarray] = None,
                       y_upper: Optional[np.ndarray] = None, **kwargs) -> float:
        """Average width of prediction intervals."""
        if y_lower is None or y_upper is None:
            return np.nan
        
        mask = ~(np.isnan(y_lower) | np.isnan(y_upper))
        if not mask.any():
            return np.nan
        
        return np.mean(y_upper[mask] - y_lower[mask])
    
    def calculate_metrics(self, y_true: np.ndarray, y_pred: np.ndarray,
                         y_lower: Optional[np.ndarray] = None,
                         y_upper: Optional[np.ndarray] = None,
                         y_train: Optional[np.ndarray] = None,
                         metrics: Optional[List[str]] = None) -> Dict[str, float]:
        """
        Calculate specified metrics.
        
        Args:
            y_true: Actual values
            y_pred: Predicted values
            y_lower: Lower prediction interval
            y_upper: Upper prediction interval
            y_train: Training data for MASE calculation
            metrics: List of metrics to calculate
            
        Returns:
            Dictionary of metric values
        """
        if metrics is None:
            metrics = ['MAE', 'RMSE', 'MAPE', 'R2']
        
        results = {}
        
        for metric_name in metrics:
            if metric_name in self.metric_functions:
                try:
                    value = self.metric_functions[metric_name](
                        y_true, y_pred,
                        y_lower=y_lower, y_upper=y_upper, y_train=y_train
                    )
                    results[metric_name] = value
                except Exception as e:
                    logger.warning(f"Error calculating {metric_name}: {e}")
                    results[metric_name] = np.nan
            else:
                logger.warning(f"Unknown metric: {metric_name}")
                results[metric_name] = np.nan
        
        return results

class WilcoxonTest:
    """Wilcoxon signed-rank test for paired forecast comparison."""
    
    def __init__(self, alpha: float = 0.05):
        self.alpha = alpha
        logger.info(f"Wilcoxon test initialized with alpha={alpha}")
    
    def wilcoxon_test(self, errors1: np.ndarray, errors2: np.ndarray) -> Tuple[float, float, bool]:
        """
        Perform Wilcoxon signed-rank test.
        
        Non-parametric test for comparing two related samples.
        Tests if median difference between paired observations is zero.
        More robust than t-test for non-normal distributions.
        
        Args:
            errors1: Forecast errors from model 1
            errors2: Forecast errors from model 2
            
        Returns:
            Tuple of (test_statistic, p_value, is_significant)
        """
        # Remove NaN values
        mask = ~(np.isnan(errors1) | np.isnan(errors2))
        if not mask.any() or len(errors1[mask]) < 5:  # Wilcoxon needs at least 5 samples
            logger.warning("Insufficient data for Wilcoxon test (need at least 5 pairs)")
            return np.nan, np.nan, False
        
        e1_clean = errors1[mask]
        e2_clean = errors2[mask]
        
        try:
            # Perform Wilcoxon signed-rank test
            statistic, p_value = stats.wilcoxon(e1_clean, e2_clean, alternative='two-sided')
            is_significant = p_value < self.alpha
            
            logger.debug(f"Wilcoxon test: statistic={statistic:.4f}, p-value={p_value:.4f}, significant={is_significant}")
            return statistic, p_value, is_significant
            
        except Exception as e:
            logger.error(f"Wilcoxon test failed: {e}")
            return np.nan, np.nan, False
    
    def compare_all_models(self, forecast_errors: Dict[str, np.ndarray]) -> pd.DataFrame:
        """
        Compare all model pairs using Wilcoxon test.
        
        Args:
            forecast_errors: Dictionary of model_name -> error_array
            
        Returns:
            DataFrame with pairwise comparison results
        """
        models = list(forecast_errors.keys())
        n_models = len(models)
        
        results = []
        
        for i in range(n_models):
            for j in range(i + 1, n_models):
                model1 = models[i]
                model2 = models[j]
                
                errors1 = forecast_errors[model1]
                errors2 = forecast_errors[model2]
                
                statistic, p_value, is_significant = self.wilcoxon_test(errors1, errors2)
                
                results.append({
                    'Model 1': model1,
                    'Model 2': model2,
                    'Wilcoxon Statistic': statistic,
                    'p-value': p_value,
                    'Significant': is_significant,
                    'Winner': model1 if np.nanmean(np.abs(errors1)) < np.nanmean(np.abs(errors2)) else model2
                })
        
        return pd.DataFrame(results)


class DieboldMarianoTest:
    """Diebold-Mariano test for forecast accuracy comparison."""
    
    def __init__(self, alpha: float = 0.05):
        self.alpha = alpha
    
    def dm_test(self, e1: np.ndarray, e2: np.ndarray, 
                loss_function: str = 'MSE') -> Tuple[float, float, bool]:
        """
        Perform Diebold-Mariano test.
        
        Args:
            e1: Forecast errors from model 1
            e2: Forecast errors from model 2
            loss_function: Loss function ('MSE', 'MAE', 'MAPE')
            
        Returns:
            Tuple of (test_statistic, p_value, is_significant)
        """
        # Remove NaN values
        mask = ~(np.isnan(e1) | np.isnan(e2))
        if not mask.any() or len(e1[mask]) < 2:
            return np.nan, np.nan, False
        
        e1_clean = e1[mask]
        e2_clean = e2[mask]
        
        # Calculate loss differential
        if loss_function == 'MSE':
            d = e1_clean**2 - e2_clean**2
        elif loss_function == 'MAE':
            d = np.abs(e1_clean) - np.abs(e2_clean)
        elif loss_function == 'MAPE':
            # Assuming errors are already percentage errors
            d = np.abs(e1_clean) - np.abs(e2_clean)
        else:
            raise ValueError(f"Unknown loss function: {loss_function}")
        
        # Calculate test statistic
        d_mean = np.mean(d)
        d_var = np.var(d, ddof=1)
        
        if d_var == 0:
            return np.nan, np.nan, False
        
        n = len(d)
        dm_stat = d_mean / np.sqrt(d_var / n)
        
        # Two-tailed test
        p_value = 2 * (1 - stats.norm.cdf(np.abs(dm_stat)))
        is_significant = p_value < self.alpha
        
        return dm_stat, p_value, is_significant
    
    def compare_all_models(self, forecast_errors: Dict[str, np.ndarray],
                          loss_function: str = 'MSE') -> pd.DataFrame:
        """
        Compare all model pairs using DM test.
        
        Args:
            forecast_errors: Dictionary of model_name -> error_array
            loss_function: Loss function for comparison
            
        Returns:
            DataFrame with pairwise comparison results
        """
        models = list(forecast_errors.keys())
        n_models = len(models)
        
        # Initialize results matrix
        results = pd.DataFrame(
            index=models, 
            columns=models
        )
        
        for i, model1 in enumerate(models):
            for j, model2 in enumerate(models):
                if i == j:
                    results.at[model1, model2] = {'dm_stat': 0.0, 'p_value': 1.0, 'significant': False}
                elif i < j:
                    # Perform DM test
                    dm_stat, p_value, significant = self.dm_test(
                        forecast_errors[model1], 
                        forecast_errors[model2],
                        loss_function
                    )
                    
                    result = {
                        'dm_stat': dm_stat,
                        'p_value': p_value,
                        'significant': significant
                    }
                    
                    results.at[model1, model2] = result
                    
                    # Symmetric result for lower triangle
                    symmetric_result = {
                        'dm_stat': -dm_stat if not np.isnan(dm_stat) else np.nan,
                        'p_value': p_value,
                        'significant': significant
                    }
                    results.at[model2, model1] = symmetric_result
        
        return results

class ResidualAnalysis:
    """Analyze forecast residuals for model diagnostics."""
    
    def __init__(self):
        pass
    
    def ljung_box_test(self, residuals: np.ndarray, lags: int = 10) -> Tuple[float, float]:
        """
        Ljung-Box test for residual autocorrelation.
        
        Args:
            residuals: Forecast residuals
            lags: Number of lags to test
            
        Returns:
            Tuple of (test_statistic, p_value)
        """
        # Remove NaN values
        clean_residuals = residuals[~np.isnan(residuals)]
        
        if len(clean_residuals) < lags + 1:
            return np.nan, np.nan
        
        try:
            result = acorr_ljungbox(clean_residuals, lags=lags, return_df=False)
            return result['lb_stat'].iloc[-1], result['lb_pvalue'].iloc[-1]
        except Exception as e:
            logger.warning(f"Ljung-Box test failed: {e}")
            return np.nan, np.nan
    
    def normality_test(self, residuals: np.ndarray) -> Tuple[float, float]:
        """
        Shapiro-Wilk test for residual normality.
        
        Args:
            residuals: Forecast residuals
            
        Returns:
            Tuple of (test_statistic, p_value)
        """
        clean_residuals = residuals[~np.isnan(residuals)]
        
        if len(clean_residuals) < 3:
            return np.nan, np.nan
        
        try:
            stat, p_value = stats.shapiro(clean_residuals)
            return stat, p_value
        except Exception as e:
            logger.warning(f"Normality test failed: {e}")
            return np.nan, np.nan
    
    def heteroscedasticity_test(self, residuals: np.ndarray, 
                               fitted_values: np.ndarray) -> Tuple[float, float]:
        """
        Breusch-Pagan test for heteroscedasticity.
        
        Args:
            residuals: Forecast residuals
            fitted_values: Fitted values from model
            
        Returns:
            Tuple of (test_statistic, p_value)
        """
        # Remove NaN values
        mask = ~(np.isnan(residuals) | np.isnan(fitted_values))
        if not mask.any() or len(residuals[mask]) < 5:
            return np.nan, np.nan
        
        clean_residuals = residuals[mask]
        clean_fitted = fitted_values[mask]
        
        try:
            # Simple Breusch-Pagan test
            squared_residuals = clean_residuals**2
            
            # Regress squared residuals on fitted values
            X = np.column_stack([np.ones(len(clean_fitted)), clean_fitted])
            
            # Use normal equations to solve for coefficients
            XtX = X.T @ X
            if np.linalg.det(XtX) == 0:
                return np.nan, np.nan
            
            beta = np.linalg.inv(XtX) @ X.T @ squared_residuals
            fitted_sq_res = X @ beta
            
            # Calculate R-squared
            ss_res = np.sum((squared_residuals - fitted_sq_res)**2)
            ss_tot = np.sum((squared_residuals - np.mean(squared_residuals))**2)
            
            if ss_tot == 0:
                return np.nan, np.nan
            
            r_squared = 1 - (ss_res / ss_tot)
            
            # Test statistic
            n = len(clean_residuals)
            lm_stat = n * r_squared
            p_value = 1 - stats.chi2.cdf(lm_stat, df=1)
            
            return lm_stat, p_value
            
        except Exception as e:
            logger.warning(f"Heteroscedasticity test failed: {e}")
            return np.nan, np.nan
    
    def analyze_residuals(self, residuals: np.ndarray, 
                         fitted_values: np.ndarray) -> Dict[str, Any]:
        """
        Comprehensive residual analysis.
        
        Args:
            residuals: Forecast residuals
            fitted_values: Fitted values from model
            
        Returns:
            Dictionary with diagnostic test results
        """
        results = {}
        
        # Basic statistics
        clean_residuals = residuals[~np.isnan(residuals)]
        if len(clean_residuals) > 0:
            results['mean'] = np.mean(clean_residuals)
            results['std'] = np.std(clean_residuals)
            results['skewness'] = stats.skew(clean_residuals)
            results['kurtosis'] = stats.kurtosis(clean_residuals)
        else:
            results.update({'mean': np.nan, 'std': np.nan, 'skewness': np.nan, 'kurtosis': np.nan})
        
        # Diagnostic tests
        lb_stat, lb_pvalue = self.ljung_box_test(residuals)
        results['ljung_box_stat'] = lb_stat
        results['ljung_box_pvalue'] = lb_pvalue
        results['autocorrelation_detected'] = lb_pvalue < 0.05 if not np.isnan(lb_pvalue) else None
        
        norm_stat, norm_pvalue = self.normality_test(residuals)
        results['normality_stat'] = norm_stat
        results['normality_pvalue'] = norm_pvalue
        results['non_normal'] = norm_pvalue < 0.05 if not np.isnan(norm_pvalue) else None
        
        het_stat, het_pvalue = self.heteroscedasticity_test(residuals, fitted_values)
        results['heteroscedasticity_stat'] = het_stat
        results['heteroscedasticity_pvalue'] = het_pvalue
        results['heteroscedasticity_detected'] = het_pvalue < 0.05 if not np.isnan(het_pvalue) else None
        
        return results

class ComprehensiveEvaluator:
    """Main evaluator orchestrating all evaluation components."""
    
    def __init__(self, config):
        self.config = config
        self.metrics_calculator = ForecastMetrics()
        self.dm_tester = DieboldMarianoTest(alpha=config.evaluation.dm_test_alpha)
        self.wilcoxon_tester = WilcoxonTest(alpha=config.evaluation.dm_test_alpha)
        self.residual_analyzer = ResidualAnalysis()
        
        self.results = {
            'metrics': {},
            'statistical_tests': {},
            'residual_analysis': {},
            'rankings': {}
        }
    
    def evaluate_single_model(self, model_name: str, forecasts: Dict[str, Dict],
                             test_data: pd.DataFrame, train_data: pd.DataFrame = None) -> Dict[str, Dict]:
        """
        Evaluate a single model across all series and horizons.
        
        Args:
            model_name: Name of the model
            forecasts: Model forecasts
            test_data: Test data
            train_data: Training data (for MASE calculation)
            
        Returns:
            Evaluation results for the model
        """
        logger.info(f"Evaluating model: {model_name}")
        
        model_results = {}
        
        for series_name in forecasts.keys():
            if series_name not in test_data.columns:
                continue
            
            test_series = test_data[series_name]
            train_series = train_data[series_name] if train_data is not None else None
            series_results = {}
            
            for horizon_key, forecast_data in forecasts[series_name].items():
                horizon = int(horizon_key.replace('m', ''))
                
                if len(test_series) >= horizon:
                    # Get actual and predicted values
                    actual = test_series.iloc[:horizon].values
                    
                    if isinstance(forecast_data, dict):
                        predicted = forecast_data.get('mean', forecast_data.get('forecast', np.full(horizon, np.nan)))
                        lower = forecast_data.get('p10', None)
                        upper = forecast_data.get('p90', None)
                    else:
                        predicted = np.array(forecast_data)
                        lower = upper = None
                    
                    # Calculate metrics
                    metrics = self.metrics_calculator.calculate_metrics(
                        actual, predicted, lower, upper,
                        train_series.values if train_series is not None else None,
                        self.config.evaluation.metrics
                    )
                    
                    # Residual analysis
                    residuals = actual - predicted
                    residual_diagnostics = self.residual_analyzer.analyze_residuals(residuals, predicted)
                    
                    series_results[horizon_key] = {
                        'metrics': metrics,
                        'residual_diagnostics': residual_diagnostics,
                        'actual': actual.tolist(),
                        'predicted': predicted.tolist(),
                        'residuals': residuals.tolist()
                    }
            
            model_results[series_name] = series_results
        
        return model_results
    
    def compare_models(self, all_forecasts: Dict[str, Dict], 
                      test_data: pd.DataFrame) -> Dict[str, Any]:
        """
        Compare multiple models using statistical tests.
        
        Args:
            all_forecasts: Dictionary of model_name -> forecasts
            test_data: Test data
            
        Returns:
            Model comparison results
        """
        logger.info("Comparing models with statistical tests")
        
        comparison_results = {}
        
        # For each series and horizon, compare all models
        for series_name in test_data.columns:
            if not any(series_name in forecasts for forecasts in all_forecasts.values()):
                continue
            
            test_series = test_data[series_name]
            series_comparisons = {}
            
            # Get all horizons available for this series
            all_horizons = set()
            for model_forecasts in all_forecasts.values():
                if series_name in model_forecasts:
                    all_horizons.update(model_forecasts[series_name].keys())
            
            for horizon_key in all_horizons:
                horizon = int(horizon_key.replace('m', ''))
                
                if len(test_series) >= horizon:
                    actual = test_series.iloc[:horizon].values
                    
                    # Collect forecast errors for all models
                    forecast_errors = {}
                    
                    for model_name, model_forecasts in all_forecasts.items():
                        if (series_name in model_forecasts and 
                            horizon_key in model_forecasts[series_name]):
                            
                            forecast_data = model_forecasts[series_name][horizon_key]
                            
                            if isinstance(forecast_data, dict):
                                predicted = forecast_data.get('mean', forecast_data.get('forecast'))
                            else:
                                predicted = np.array(forecast_data)
                            
                            if predicted is not None:
                                errors = actual - predicted
                                forecast_errors[model_name] = errors
                    
                    # Perform pairwise DM tests
                    if len(forecast_errors) >= 2:
                        dm_results = self.dm_tester.compare_all_models(forecast_errors)
                        wilcoxon_results = self.wilcoxon_tester.compare_all_models(forecast_errors)
                        series_comparisons[horizon_key] = {
                            'dm_test_results': dm_results.to_dict(),
                            'wilcoxon_test_results': wilcoxon_results.to_dict(),
                            'models_compared': list(forecast_errors.keys())
                        }
            
            comparison_results[series_name] = series_comparisons
        
        return comparison_results
    
    def rank_models(self, evaluation_results: Dict[str, Dict]) -> Dict[str, Dict]:
        """
        Rank models by performance across metrics.
        
        Args:
            evaluation_results: Results from evaluate_single_model for all models
            
        Returns:
            Model rankings
        """
        logger.info("Ranking models by performance")
        
        rankings = {}
        
        # Collect all metrics for ranking
        for series_name in set().union(*[results.keys() for results in evaluation_results.values()]):
            series_rankings = {}
            
            for horizon_key in set().union(*[
                series_data.keys() 
                for results in evaluation_results.values() 
                for series_data in [results.get(series_name, {})]
            ]):
                
                # Collect metric values for all models
                model_metrics = {}
                
                for model_name, model_results in evaluation_results.items():
                    if (series_name in model_results and 
                        horizon_key in model_results[series_name]):
                        
                        metrics = model_results[series_name][horizon_key]['metrics']
                        model_metrics[model_name] = metrics
                
                if len(model_metrics) >= 2:
                    # Rank by each metric
                    metric_rankings = {}
                    
                    for metric_name in self.config.evaluation.metrics:
                        metric_values = {}
                        
                        for model_name, metrics in model_metrics.items():
                            if metric_name in metrics and not np.isnan(metrics[metric_name]):
                                metric_values[model_name] = metrics[metric_name]
                        
                        if metric_values:
                            # Sort by metric (lower is better for error metrics, higher for R2)
                            reverse = metric_name in ['R2', 'Coverage']
                            sorted_models = sorted(metric_values.items(), 
                                                 key=lambda x: x[1], reverse=reverse)
                            
                            metric_rankings[metric_name] = {
                                model: rank + 1 for rank, (model, _) in enumerate(sorted_models)
                            }
                    
                    # Calculate average rank
                    if metric_rankings:
                        avg_ranks = {}
                        for model_name in model_metrics.keys():
                            ranks = [rankings.get(model_name, len(model_metrics) + 1) 
                                   for rankings in metric_rankings.values()]
                            avg_ranks[model_name] = np.mean(ranks)
                        
                        # Overall ranking
                        overall_ranking = sorted(avg_ranks.items(), key=lambda x: x[1])
                        
                        series_rankings[horizon_key] = {
                            'metric_rankings': metric_rankings,
                            'average_ranks': avg_ranks,
                            'overall_ranking': [model for model, _ in overall_ranking]
                        }
            
            rankings[series_name] = series_rankings
        
        return rankings
    
    def run_comprehensive_evaluation(self, all_forecasts: Dict[str, Dict],
                                   test_data: pd.DataFrame,
                                   train_data: pd.DataFrame = None) -> Dict[str, Any]:
        """
        Run complete evaluation pipeline.
        
        Args:
            all_forecasts: Dictionary of model_name -> forecasts
            test_data: Test data
            train_data: Training data
            
        Returns:
            Complete evaluation results
        """
        logger.info("Starting comprehensive evaluation")
        
        # Evaluate each model individually
        model_evaluations = {}
        for model_name, forecasts in all_forecasts.items():
            model_evaluations[model_name] = self.evaluate_single_model(
                model_name, forecasts, test_data, train_data
            )
        
        # Compare models statistically
        statistical_comparisons = self.compare_models(all_forecasts, test_data)
        
        # Rank models
        model_rankings = self.rank_models(model_evaluations)
        
        # Store results
        self.results = {
            'individual_evaluations': model_evaluations,
            'statistical_comparisons': statistical_comparisons,
            'model_rankings': model_rankings
        }
        
        logger.info("Comprehensive evaluation completed")
        
        return self.results
    
    def save_results(self, output_dir: str) -> None:
        """Save evaluation results to files."""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Save main results
        with open(output_path / "evaluation_results.json", 'w') as f:
            # Convert numpy types for JSON serialization
            json_results = self._convert_for_json(self.results)
            json.dump(json_results, f, indent=2)
        
        # Save summary tables
        self._save_summary_tables(output_path)
        
        logger.info(f"Evaluation results saved to {output_path}")
    
    def _convert_for_json(self, obj: Any) -> Any:
        """Convert numpy types to JSON-serializable types."""
        if isinstance(obj, dict):
            return {key: self._convert_for_json(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_for_json(item) for item in obj]
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, (np.integer, np.floating)):
            return float(obj)
        elif isinstance(obj, np.bool_):
            return bool(obj)
        elif pd.isna(obj):
            return None
        else:
            return obj
    
    def _save_summary_tables(self, output_path: Path) -> None:
        """Save summary tables as CSV files."""
        try:
            # Create metric summary table
            metric_summary = []
            
            for model_name, model_results in self.results['individual_evaluations'].items():
                for series_name, series_results in model_results.items():
                    for horizon_key, horizon_results in series_results.items():
                        metrics = horizon_results['metrics']
                        
                        row = {
                            'Model': model_name,
                            'Series': series_name,
                            'Horizon': horizon_key,
                            **metrics
                        }
                        metric_summary.append(row)
            
            if metric_summary:
                summary_df = pd.DataFrame(metric_summary)
                summary_df.to_csv(output_path / "metric_summary.csv", index=False)
            
            # Create ranking summary
            ranking_summary = []
            
            for series_name, series_rankings in self.results['model_rankings'].items():
                for horizon_key, horizon_rankings in series_rankings.items():
                    if 'overall_ranking' in horizon_rankings:
                        for rank, model in enumerate(horizon_rankings['overall_ranking'], 1):
                            ranking_summary.append({
                                'Series': series_name,
                                'Horizon': horizon_key,
                                'Rank': rank,
                                'Model': model,
                                'Average_Rank': horizon_rankings['average_ranks'].get(model, np.nan)
                            })
            
            if ranking_summary:
                ranking_df = pd.DataFrame(ranking_summary)
                ranking_df.to_csv(output_path / "model_rankings.csv", index=False)
            
        except Exception as e:
            logger.warning(f"Error saving summary tables: {e}")