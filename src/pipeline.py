"""Main pipeline orchestrator for AI adoption forecasting."""

import logging
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple
from pathlib import Path
import json
import time
from datetime import datetime

# Import pipeline components
from src.config import Config
from src.data.ingestion import DataIngestionPipeline
from src.data.preprocessing import TimeSeriesPreprocessor
from src.models.baselines import BaselineEvaluator
from src.models.chronos_model import ChronosEvaluator
from src.hybrid.residual_correction import DualHybridCorrector
from src.xai.explainability import ThreeLayerXAIPipeline
from src.evaluation.metrics import ComprehensiveEvaluator

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('pipeline.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class AIAdoptionForecaster:
    """Main pipeline orchestrator for AI adoption forecasting."""
    
    def __init__(self, config: Config = None):
        """
        Initialize the forecasting pipeline.
        
        Args:
            config: Configuration object (uses default if None)
        """
        self.config = config or Config()
        
        # Initialize pipeline components
        self.data_ingester = DataIngestionPipeline(self.config)
        self.preprocessor = TimeSeriesPreprocessor(self.config)
        self.baseline_evaluator = BaselineEvaluator(self.config)
        self.chronos_evaluator = ChronosEvaluator(self.config)
        self.hybrid_corrector = DualHybridCorrector(self.config)
        self.xai_pipeline = ThreeLayerXAIPipeline(self.config)
        self.evaluator = ComprehensiveEvaluator(self.config)
        
        # Results storage
        self.results = {
            'raw_data': {},
            'processed_data': {},
            'baseline_results': {},
            'chronos_results': {},
            'hybrid_results': {},
            'xai_results': {},
            'evaluation_results': {},
            'metadata': {}
        }
        
        # Create output directories
        self._setup_directories()
        
        logger.info("AI Adoption Forecaster initialized")
    
    def _setup_directories(self) -> None:
        """Create necessary output directories."""
        directories = [
            self.config.data_dir,
            self.config.results_dir,
            self.config.models_dir,
            f"{self.config.data_dir}/raw",
            f"{self.config.data_dir}/processed",
            f"{self.config.data_dir}/cache",
            f"{self.config.results_dir}/baselines",
            f"{self.config.results_dir}/chronos",
            f"{self.config.results_dir}/hybrid",
            f"{self.config.results_dir}/xai",
            f"{self.config.results_dir}/evaluation"
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)
    
    def stage_1_data_ingestion(self) -> Dict[str, pd.DataFrame]:
        """
        Stage 1: Data ingestion from Google Trends, arXiv, GitHub, funding, jobs.
        
        Returns:
            Raw proxy datasets as a dict
        """
        logger.info("=" * 60)
        logger.info("STAGE 1: DATA INGESTION")
        logger.info("=" * 60)
        
        start_time = time.time()
        
        try:
            raw_dfs = self.data_ingester.ingest_all_data_extended()

            # Store results
            self.results["raw_data"] = raw_dfs

            # Log summary
            for name, df in raw_dfs.items():
                logger.info(f"{name} data shape: {df.shape}")
                logger.info(f"{name} date range: {df.index.min()} to {df.index.max()}")
            
            elapsed_time = time.time() - start_time
            logger.info(f"Stage 1 completed in {elapsed_time:.2f} seconds")
            
            return raw_dfs
            
        except Exception as e:
            logger.error(f"Stage 1 failed: {e}")
            raise
    
    def stage_2_preprocessing(self, raw_dfs: Dict[str, pd.DataFrame]) -> Tuple[pd.DataFrame, Dict]:
        """
        Stage 2: Data preprocessing pipeline.
        
        Args:
            raw_dfs: Raw proxy datasets
            
        Returns:
            Tuple of (processed_data, metadata)
        """
        logger.info("=" * 60)
        logger.info("STAGE 2: DATA PREPROCESSING")
        logger.info("=" * 60)
        
        start_time = time.time()
        
        try:
            # Run multi-source preprocessing and produce a single combined matrix
            processed_data, metadata = self.preprocessor.preprocess_sources(
                raw_dfs,
                smoothing_sources=["trends"],
            )

            # Store results
            self.results["processed_data"] = {"combined": processed_data, "metadata": metadata}

            # Log summary
            logger.info(f"Processed combined shape: {processed_data.shape}")
            logger.info(f"Train/test split at index: {metadata.get('train_end_idx', 'N/A')}")
            logger.info(f"Preprocessing steps: {metadata.get('preprocessing_steps', [])}")
            
            elapsed_time = time.time() - start_time
            logger.info(f"Stage 2 completed in {elapsed_time:.2f} seconds")
            
            return processed_data, metadata
            
        except Exception as e:
            logger.error(f"Stage 2 failed: {e}")
            raise
    
    def stage_3_baseline_models(self, train_data: pd.DataFrame, 
                               test_data: pd.DataFrame) -> Dict[str, Dict]:
        """
        Stage 3: Baseline model evaluation.
        
        Args:
            train_data: Training data
            test_data: Test data
            
        Returns:
            Baseline model results
        """
        logger.info("=" * 60)
        logger.info("STAGE 3: BASELINE MODELS")
        logger.info("=" * 60)
        
        start_time = time.time()
        
        try:
            # Initialize and evaluate baseline models
            baseline_results = self.baseline_evaluator.evaluate_all_models(train_data, test_data)
            
            # Store results
            self.results['baseline_results'] = baseline_results
            
            # Log summary
            models_evaluated = list(self.baseline_evaluator.models.keys())
            logger.info(f"Baseline models evaluated: {models_evaluated}")
            logger.info(f"Series evaluated: {list(baseline_results.keys())}")
            
            elapsed_time = time.time() - start_time
            logger.info(f"Stage 3 completed in {elapsed_time:.2f} seconds")
            
            return baseline_results
            
        except Exception as e:
            logger.error(f"Stage 3 failed: {e}")
            raise
    
    def stage_4_chronos_core(self, train_data: pd.DataFrame, 
                            test_data: pd.DataFrame) -> Tuple[Dict, Dict]:
        """
        Stage 4: Chronos T5-Large zero-shot forecasting.
        
        Args:
            train_data: Training data
            test_data: Test data
            
        Returns:
            Tuple of (chronos_forecasts, chronos_evaluation)
        """
        logger.info("=" * 60)
        logger.info("STAGE 4: CHRONOS T5-LARGE CORE")
        logger.info("=" * 60)
        
        start_time = time.time()
        
        try:
            # Run Chronos evaluation
            chronos_forecasts, chronos_evaluation = self.chronos_evaluator.run_evaluation(
                train_data, test_data
            )
            
            # Store results
            self.results['chronos_results'] = {
                'forecasts': chronos_forecasts,
                'evaluation': chronos_evaluation
            }
            
            # Save forecast arrays for API access
            self._save_forecast_arrays(chronos_forecasts, train_data, test_data)
            
            # Log summary
            logger.info(f"Chronos model: {self.config.model.chronos_model}")
            logger.info(f"Series forecasted: {list(chronos_forecasts.keys())}")
            logger.info(f"Horizons: {self.config.model.horizons}")
            logger.info(f"Context length: {self.config.model.chronos_context_length}")
            
            elapsed_time = time.time() - start_time
            logger.info(f"Stage 4 completed in {elapsed_time:.2f} seconds")
            
            return chronos_forecasts, chronos_evaluation
            
        except Exception as e:
            logger.error(f"Stage 4 failed: {e}")
            raise
    
    def stage_5_hybrid_correction(self, train_data: pd.DataFrame,
                                 chronos_forecasts: Dict[str, Dict]) -> Dict[str, Any]:
        """
        Stage 5: Dual hybrid residual correction.
        
        Args:
            train_data: Training data
            chronos_forecasts: Chronos base forecasts
            
        Returns:
            Hybrid correction results
        """
        logger.info("=" * 60)
        logger.info("STAGE 5: DUAL HYBRID RESIDUAL CORRECTION")
        logger.info("=" * 60)
        
        start_time = time.time()
        
        try:
            # Run hybrid correction pipeline
            hybrid_results = self.hybrid_corrector.run_hybrid_correction(
                train_data,
                chronos_forecasts,
                chronos_forecaster=self.chronos_evaluator.forecaster,
            )
            
            # Store results
            self.results['hybrid_results'] = hybrid_results
            
            # Save results
            self.hybrid_corrector.save_results(f"{self.config.results_dir}/hybrid")
            
            # Log summary
            logger.info("Branch A (Chronos + ARIMA) completed")
            logger.info("Branch B (Chronos + XGBoost) completed")
            logger.info(f"Series corrected: {list(hybrid_results['branch_b'].keys())}")
            
            elapsed_time = time.time() - start_time
            logger.info(f"Stage 5 completed in {elapsed_time:.2f} seconds")
            
            return hybrid_results
            
        except Exception as e:
            logger.error(f"Stage 5 failed: {e}")
            raise
    
    def stage_6_xai_pipeline(self, chronos_results: Dict[str, Dict],
                            hybrid_results: Dict[str, Any],
                            historical_time_indices: Dict[str, pd.DatetimeIndex],
                            forecast_time_indices: Dict[str, pd.DatetimeIndex]) -> Dict[str, Any]:
        """
        Stage 6: Three-layer XAI pipeline.
        
        Args:
            chronos_results: Chronos results with attention weights
            hybrid_results: Hybrid correction results with SHAP values
            historical_time_indices: Historical time indices for Layer 1 (attention)
            forecast_time_indices: Forecast time indices for Layer 3 (event attribution)
            
        Returns:
            XAI pipeline results
        """
        logger.info("=" * 60)
        logger.info("STAGE 6: THREE-LAYER XAI PIPELINE")
        logger.info("=" * 60)
        
        start_time = time.time()
        
        try:
            # Run XAI pipeline
            xai_results = self.xai_pipeline.run_full_xai_pipeline(
                chronos_results["forecasts"],
                hybrid_results,
                historical_time_indices,
                forecast_time_indices,
            )
            
            # Store results
            self.results['xai_results'] = xai_results
            
            # Save results and visualizations
            self.xai_pipeline.save_all_results(
                f"{self.config.results_dir}/xai",
                historical_time_indices,
            )
            
            # Log summary
            logger.info("Layer 1 (Attention heatmaps) completed")
            logger.info("Layer 2 (Window-SHAP analysis) completed")
            logger.info("Layer 3 (Event attribution) completed")
            
            elapsed_time = time.time() - start_time
            logger.info(f"Stage 6 completed in {elapsed_time:.2f} seconds")
            
            return xai_results
            
        except Exception as e:
            logger.error(f"Stage 6 failed: {e}")
            raise
    
    def stage_7_evaluation(self, test_data: pd.DataFrame, 
                          train_data: pd.DataFrame) -> Dict[str, Any]:
        """
        Stage 7: Comprehensive evaluation and statistical testing.
        
        Args:
            test_data: Test data
            train_data: Training data
            
        Returns:
            Evaluation results
        """
        logger.info("=" * 60)
        logger.info("STAGE 7: COMPREHENSIVE EVALUATION")
        logger.info("=" * 60)
        
        start_time = time.time()
        
        try:
            # Collect all forecasts for comparison
            all_forecasts = {}
            
            # Add baseline results
            if self.results['baseline_results']:
                # baseline_evaluator.results is structured as:
                #   series_name -> model_name -> horizon_key -> {forecast, actual, metrics}
                baseline_results = self.baseline_evaluator.results
                for series_name, per_series_models in baseline_results.items():
                    for model_name, per_model_horizons in per_series_models.items():
                        all_forecasts.setdefault(model_name, {})
                        all_forecasts[model_name].setdefault(series_name, {})

                        for horizon_key, horizon_payload in per_model_horizons.items():
                            if "forecast" in horizon_payload:
                                all_forecasts[model_name][series_name][horizon_key] = {
                                    "forecast": np.array(horizon_payload["forecast"])
                                }
            
            # Add Chronos results
            if self.results['chronos_results']:
                all_forecasts['Chronos_Base'] = self.results['chronos_results']['forecasts']
            
            # Add hybrid results
            if self.results['hybrid_results']:
                all_forecasts['Chronos_ARIMA'] = self.results['hybrid_results']['branch_a']
                all_forecasts['Chronos_XGBoost'] = self.results['hybrid_results']['branch_b']
            
            # Run comprehensive evaluation
            evaluation_results = self.evaluator.run_comprehensive_evaluation(
                all_forecasts, test_data, train_data
            )
            
            # Store results
            self.results['evaluation_results'] = evaluation_results
            
            # Save results
            self.evaluator.save_results(f"{self.config.results_dir}/evaluation")
            
            # Log summary
            logger.info(f"Models compared: {list(all_forecasts.keys())}")
            logger.info("Statistical significance testing completed")
            logger.info("Model rankings calculated")
            
            elapsed_time = time.time() - start_time
            logger.info(f"Stage 7 completed in {elapsed_time:.2f} seconds")
            
            return evaluation_results
            
        except Exception as e:
            logger.error(f"Stage 7 failed: {e}")
            raise
    
    def run_full_pipeline(self) -> Dict[str, Any]:
        """
        Run the complete 7-stage forecasting pipeline.
        
        Returns:
            Complete pipeline results
        """
        logger.info("*" * 80)
        logger.info("STARTING AI ADOPTION FORECASTING PIPELINE")
        logger.info("*" * 80)
        
        pipeline_start_time = time.time()
        
        try:
            # Stage 1: Data Ingestion
            raw_dfs = self.stage_1_data_ingestion()
            
            # Stage 2: Preprocessing
            all_processed_data, preprocessing_metadata = self.stage_2_preprocessing(raw_dfs)
            
            # Split into train/test
            train_end_idx = preprocessing_metadata['train_end_idx']
            train_data = all_processed_data.iloc[:train_end_idx]
            test_data = all_processed_data.iloc[train_end_idx:]
            
            logger.info(f"Train data shape: {train_data.shape}")
            logger.info(f"Test data shape: {test_data.shape}")
            
            # Stage 3: Baseline Models
            baseline_results = self.stage_3_baseline_models(train_data, test_data)
            
            # Stage 4: Chronos Core
            chronos_forecasts, chronos_evaluation = self.stage_4_chronos_core(train_data, test_data)
            
            # Stage 5: Hybrid Correction
            hybrid_results = self.stage_5_hybrid_correction(train_data, chronos_forecasts)
            
            # Stage 6: XAI Pipeline
            historical_time_indices = {col: train_data.index for col in train_data.columns}
            max_horizon = max(self.config.model.horizons)
            forecast_start = train_data.index[-1] + pd.DateOffset(months=1)
            forecast_idx = pd.date_range(
                start=forecast_start,
                periods=max_horizon,
                freq="MS",
            )
            forecast_time_indices = {col: forecast_idx for col in train_data.columns}
            xai_results = self.stage_6_xai_pipeline(
                {'forecasts': chronos_forecasts, 'evaluation': chronos_evaluation},
                hybrid_results,
                historical_time_indices,
                forecast_time_indices,
            )
            
            # Stage 7: Evaluation
            evaluation_results = self.stage_7_evaluation(test_data, train_data)
            
            # Store metadata
            self.results['metadata'] = {
                'pipeline_start_time': datetime.fromtimestamp(pipeline_start_time).isoformat(),
                'pipeline_end_time': datetime.now().isoformat(),
                'total_runtime_seconds': time.time() - pipeline_start_time,
                'config': {
                    'data_keywords': self.config.data.trends_keywords,
                    'arxiv_categories': self.config.data.arxiv_categories,
                    'chronos_model': self.config.model.chronos_model,
                    'forecast_horizons': self.config.model.horizons,
                    'evaluation_metrics': self.config.evaluation.metrics
                },
                'data_summary': {
                    'train_samples': len(train_data),
                    'test_samples': len(test_data),
                    'total_series': len(all_processed_data.columns),
                    'date_range': f"{all_processed_data.index.min()} to {all_processed_data.index.max()}"
                }
            }
            
            # Save complete results
            self._save_complete_results()
            
            # Log final summary
            total_time = time.time() - pipeline_start_time
            logger.info("*" * 80)
            logger.info("PIPELINE COMPLETED SUCCESSFULLY")
            logger.info(f"Total runtime: {total_time:.2f} seconds ({total_time/60:.1f} minutes)")
            logger.info(f"Results saved to: {self.config.results_dir}")
            logger.info("*" * 80)
            
            return self.results
            
        except Exception as e:
            logger.error(f"Pipeline failed: {e}")
            logger.error("Check pipeline.log for detailed error information")
            raise
    
    def _save_forecast_arrays(self, chronos_forecasts: Dict, train_data: pd.DataFrame, 
                             test_data: pd.DataFrame) -> None:
        """
        Save forecast arrays and historical data for API access.
        
        Args:
            chronos_forecasts: Chronos forecast results
            train_data: Training data (historical)
            test_data: Test data (for validation)
        """
        try:
            forecast_dir = Path(self.config.results_dir) / "chronos"
            forecast_dir.mkdir(exist_ok=True)
            
            # Save historical data for each series
            historical_data = {}
            for col in train_data.columns:
                historical_data[col] = {
                    'dates': train_data.index.strftime('%Y-%m-%d').tolist(),
                    'values': train_data[col].tolist()
                }
            
            # Save historical data
            with open(forecast_dir / "historical_data.json", 'w') as f:
                json.dump(historical_data, f, indent=2)
            
            logger.info(f"Saved historical data for {len(historical_data)} series")
            
            # Save forecast arrays for each series
            for series_name, forecast_data in chronos_forecasts.items():
                try:
                    # Extract forecast information
                    series_forecast = {
                        'series_name': series_name,
                        'horizons': {}
                    }
                    
                    # Process each horizon
                    for horizon in self.config.model.horizons:
                        # Try both integer and string keys (e.g., 6 and "6m")
                        horizon_key = f"{horizon}m"
                        if horizon_key in forecast_data:
                            horizon_data = forecast_data[horizon_key]
                        elif horizon in forecast_data:
                            horizon_data = forecast_data[horizon]
                        else:
                            continue
                        
                        # Generate forecast dates
                        last_train_date = train_data.index[-1]
                        forecast_dates = pd.date_range(
                            start=last_train_date + pd.DateOffset(months=1),
                            periods=horizon,
                            freq='MS'
                        )
                        
                        # Extract mean and quantiles
                        if isinstance(horizon_data, dict):
                            mean_forecast = horizon_data.get('mean', [])
                            p10_forecast = horizon_data.get('p10', [])
                            p50_forecast = horizon_data.get('p50', [])
                            p90_forecast = horizon_data.get('p90', [])
                        elif isinstance(horizon_data, np.ndarray):
                            mean_forecast = horizon_data.tolist() if len(horizon_data.shape) == 1 else horizon_data.mean(axis=0).tolist()
                            p10_forecast = []
                            p50_forecast = []
                            p90_forecast = []
                        else:
                            mean_forecast = []
                            p10_forecast = []
                            p50_forecast = []
                            p90_forecast = []
                        
                        series_forecast['horizons'][str(horizon)] = {
                            'dates': forecast_dates.strftime('%Y-%m-%d').tolist(),
                            'mean': mean_forecast,
                            'p10': p10_forecast,
                            'p50': p50_forecast if p50_forecast else mean_forecast,
                            'p90': p90_forecast
                        }
                    
                    # Save to JSON file
                    safe_series_name = series_name.replace('/', '_').replace(' ', '_')
                    output_file = forecast_dir / f"{safe_series_name}_forecast.json"
                    
                    with open(output_file, 'w') as f:
                        json.dump(series_forecast, f, indent=2)
                    
                    logger.info(f"Saved forecast arrays for {series_name}")
                    
                except Exception as e:
                    logger.warning(f"Could not save forecast for {series_name}: {e}")
            
        except Exception as e:
            logger.warning(f"Could not save forecast arrays: {e}")
    
    def _save_complete_results(self) -> None:
        """Save complete pipeline results to JSON file."""
        try:
            output_file = Path(self.config.results_dir) / "complete_results.json"
            
            # Convert results for JSON serialization
            json_results = self._convert_results_for_json(self.results)
            
            with open(output_file, 'w') as f:
                json.dump(json_results, f, indent=2)
            
            logger.info(f"Complete results saved to {output_file}")
            
        except Exception as e:
            logger.warning(f"Could not save complete results: {e}")
    
    def _convert_results_for_json(self, obj: Any) -> Any:
        """Convert complex objects to JSON-serializable format."""
        if isinstance(obj, dict):
            return {key: self._convert_results_for_json(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_results_for_json(item) for item in obj]
        elif isinstance(obj, pd.DataFrame):
            return {
                'data': obj.to_dict('records'),
                'index': obj.index.tolist(),
                'columns': obj.columns.tolist()
            }
        elif isinstance(obj, pd.Series):
            return {
                'data': obj.tolist(),
                'index': obj.index.tolist(),
                'name': obj.name
            }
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
    
    def generate_summary_report(self) -> str:
        """
        Generate a summary report of pipeline results.
        
        Returns:
            Summary report as string
        """
        if not self.results.get('evaluation_results'):
            return "Pipeline not yet completed. Run run_full_pipeline() first."
        
        report_lines = [
            "=" * 80,
            "AI ADOPTION FORECASTING PIPELINE - SUMMARY REPORT",
            "=" * 80,
            "",
            f"Pipeline completed: {self.results['metadata']['pipeline_end_time']}",
            f"Total runtime: {self.results['metadata']['total_runtime_seconds']:.1f} seconds",
            "",
            "DATA SUMMARY:",
            f"  • Training samples: {self.results['metadata']['data_summary']['train_samples']}",
            f"  • Test samples: {self.results['metadata']['data_summary']['test_samples']}",
            f"  • Time series: {self.results['metadata']['data_summary']['total_series']}",
            f"  • Date range: {self.results['metadata']['data_summary']['date_range']}",
            "",
            "MODELS EVALUATED:",
        ]
        
        # Add model performance summary
        try:
            evaluation_results = self.results['evaluation_results']
            if 'model_rankings' in evaluation_results:
                report_lines.append("  Model Rankings (by average performance):")
                
                # Get overall best models across all series/horizons
                all_rankings = []
                for series_rankings in evaluation_results['model_rankings'].values():
                    for horizon_rankings in series_rankings.values():
                        if 'overall_ranking' in horizon_rankings:
                            all_rankings.extend(horizon_rankings['overall_ranking'])
                
                if all_rankings:
                    from collections import Counter
                    model_counts = Counter(all_rankings)
                    
                    for i, (model, count) in enumerate(model_counts.most_common(5), 1):
                        report_lines.append(f"    {i}. {model} (appeared in top ranks {count} times)")
        
        except Exception as e:
            report_lines.append(f"  Error generating model rankings: {e}")
        
        report_lines.extend([
            "",
            "XAI COMPONENTS COMPLETED:",
            "  ✓ Layer 1: Attention heatmaps from Chronos T5-Large",
            "  ✓ Layer 2: Window-SHAP analysis from XGBoost branch",
            "  ✓ Layer 3: Event attribution to AI milestones",
            "",
            f"Results saved to: {self.config.results_dir}",
            "=" * 80
        ])
        
        return "\n".join(report_lines)

# Convenience function for quick pipeline execution
def run_ai_forecasting_pipeline(config: Config = None) -> Dict[str, Any]:
    """
    Convenience function to run the complete AI adoption forecasting pipeline.
    
    Args:
        config: Configuration object (uses default if None)
        
    Returns:
        Complete pipeline results
    """
    forecaster = AIAdoptionForecaster(config)
    results = forecaster.run_full_pipeline()
    
    # Print summary report
    print(forecaster.generate_summary_report())
    
    return results

if __name__ == "__main__":
    # Run pipeline with default configuration
    results = run_ai_forecasting_pipeline()