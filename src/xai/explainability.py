"""Three-layer XAI pipeline: Attention heatmaps + Window-SHAP + Event attribution."""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, List, Tuple, Optional, Any
import logging
from pathlib import Path
import json
import re
from datetime import datetime, timedelta

try:
    import shap
    SHAP_AVAILABLE = True
except ImportError:
    SHAP_AVAILABLE = False

try:
    import plotly.graph_objects as go
    import plotly.express as px
    from plotly.subplots import make_subplots
    PLOTLY_AVAILABLE = True
except ImportError:
    PLOTLY_AVAILABLE = False

logger = logging.getLogger(__name__)

def safe_filename_part(value: Any) -> str:
    """Convert labels like 'AI/ML job postings' into safe filename parts."""
    return re.sub(r'[<>:"/\\|?*\s]+', '_', str(value)).strip('._') or 'unnamed'

class AttentionHeatmapExtractor:
    """XAI Layer 1: Chronos attention heatmap visualization."""
    
    def __init__(self, config):
        self.config = config
        self.attention_data = {}
    
    def extract_attention_weights(self, chronos_results: Dict[str, Dict]) -> Dict[str, Dict]:
        """
        Extract attention weights from Chronos results.
        
        Args:
            chronos_results: Chronos forecast results with attention weights
            
        Returns:
            Dictionary of attention weights per series/horizon
        """
        logger.info("Extracting attention weights for Layer 1 XAI")
        
        attention_weights = {}
        
        for series_name, series_data in chronos_results.items():
            attention_weights[series_name] = {}
            
            for horizon_key, horizon_data in series_data.items():
                if 'attention_weights' in horizon_data and horizon_data['attention_weights'] is not None:
                    attention_weights[series_name][horizon_key] = horizon_data['attention_weights']
                else:
                    logger.warning(f"No attention weights found for {series_name} {horizon_key}")
        
        self.attention_data = attention_weights
        return attention_weights
    
    def create_attention_heatmap(self, attention_weights: np.ndarray,
                                series_name: str, horizon: str,
                                time_index: pd.DatetimeIndex = None) -> plt.Figure:
        """
        Create attention heatmap visualization.
        
        Args:
            attention_weights: Attention weight matrix
            series_name: Name of the time series
            horizon: Forecast horizon
            time_index: Time index for x-axis labels
            
        Returns:
            Matplotlib figure
        """
        logger.debug(f"Creating attention heatmap for {series_name} {horizon}")
        
        try:
            if attention_weights is None:
                raise ValueError("attention_weights is None")

            # Normalize attention weights to a single 1D vector: attention to each historical step.
            # Expected shapes from Chronos hook:
            # - (batch, seq_len, seq_len) where the last dim is "source/history"
            # - or (seq_len, seq_len)
            if attention_weights.ndim == 3:
                # Average over query dimension -> (batch, seq_len_source), then average over batch -> (seq_len_source,)
                attention_vec = attention_weights.mean(axis=1).mean(axis=0)
            elif attention_weights.ndim == 2:
                # Average over query dimension -> (seq_len_source,)
                attention_vec = attention_weights.mean(axis=0)
            else:
                attention_vec = np.array(attention_weights).reshape(-1)

            attention_vec = np.array(attention_vec).astype(float).squeeze()
            if attention_vec.ndim != 1 or len(attention_vec) == 0:
                raise ValueError(f"Unexpected attention_vec shape: {attention_vec.shape}")

            # Create figure
            fig, ax = plt.subplots(figsize=(12, 8))

            # Create time labels from the end of the historical index.
            if time_index is not None and len(time_index) >= len(attention_vec):
                x_labels = [t.strftime("%Y-%m") for t in time_index[-len(attention_vec):]]
            else:
                x_labels = [f"t-{i}" for i in range(len(attention_vec) - 1, -1, -1)]

            sns.heatmap(
                attention_vec.reshape(1, -1),
                xticklabels=x_labels,
                yticklabels=["Attention to history"],
                cmap=self.config.xai.attention_cmap,
                cbar_kws={"label": "Attention Weight"},
                ax=ax,
            )

            ax.set_title(f"Attention Heatmap: {series_name} ({horizon})")
            ax.set_xlabel("Historical Time Steps")
            ax.set_ylabel("")

            plt.xticks(rotation=45)
            plt.tight_layout()

            return fig
            
        except Exception as e:
            logger.error(f"Error creating attention heatmap: {e}")
            # Return empty figure
            fig, ax = plt.subplots(figsize=(12, 8))
            ax.text(0.5, 0.5, f'Error creating heatmap: {e}', 
                   ha='center', va='center', transform=ax.transAxes)
            return fig
    
    def create_all_attention_heatmaps(self, time_indices: Dict[str, pd.DatetimeIndex] = None) -> Dict[str, Dict]:
        """Create attention heatmaps for all series and horizons."""
        logger.info("Creating attention heatmaps for all series")
        
        heatmap_figures = {}
        
        for series_name, series_attention in self.attention_data.items():
            heatmap_figures[series_name] = {}
            
            for horizon_key, attention_weights in series_attention.items():
                time_index = time_indices.get(series_name) if time_indices else None
                
                fig = self.create_attention_heatmap(
                    attention_weights, series_name, horizon_key, time_index
                )
                
                heatmap_figures[series_name][horizon_key] = fig
        
        return heatmap_figures
    
    def save_attention_heatmaps(self, output_dir: str, 
                               time_indices: Dict[str, pd.DatetimeIndex] = None) -> None:
        """Save all attention heatmaps to files."""
        output_path = Path(output_dir) / "attention_heatmaps"
        output_path.mkdir(parents=True, exist_ok=True)
        
        heatmaps = self.create_all_attention_heatmaps(time_indices)
        
        for series_name, series_heatmaps in heatmaps.items():
            for horizon_key, fig in series_heatmaps.items():
                filename = f"attention_{safe_filename_part(series_name)}_{safe_filename_part(horizon_key)}.png"
                fig.savefig(output_path / filename, dpi=300, bbox_inches='tight')
                plt.close(fig)
        
        logger.info(f"Attention heatmaps saved to {output_path}")

class WindowSHAPAnalyzer:
    """XAI Layer 2: Window-SHAP analysis for XGBoost branch."""
    
    def __init__(self, config):
        self.config = config
        self.window_size = config.xai.shap_window_size
        self.shap_data = {}
    
    def extract_shap_values(self, hybrid_results: Dict[str, Dict]) -> Dict[str, Dict]:
        """
        Extract SHAP values from XGBoost hybrid branch results.
        
        Args:
            hybrid_results: Hybrid correction results
            
        Returns:
            Dictionary of SHAP values per series/horizon
        """
        logger.info("Extracting SHAP values for Layer 2 XAI")
        
        shap_values = {}
        
        # Extract from Branch B (XGBoost) results
        branch_b_results = hybrid_results.get('branch_b', {})
        
        for series_name, series_data in branch_b_results.items():
            shap_values[series_name] = {}
            
            for horizon_key, horizon_data in series_data.items():
                if 'shap_values' in horizon_data and horizon_data['shap_values'] is not None:
                    shap_values[series_name][horizon_key] = np.array(horizon_data['shap_values'])
                else:
                    logger.warning(f"No SHAP values found for {series_name} {horizon_key}")
        
        self.shap_data = shap_values
        return shap_values
    
    def apply_window_shap(self, shap_values: np.ndarray) -> np.ndarray:
        """
        Apply Window-SHAP to reduce temporal lag artifacts.
        
        Args:
            shap_values: Raw SHAP values matrix
            
        Returns:
            Window-averaged SHAP values
        """
        if shap_values.ndim == 1:
            shap_values = shap_values.reshape(1, -1)
        
        windowed_shap = np.zeros_like(shap_values)
        
        for i in range(shap_values.shape[0]):  # For each timestep
            for j in range(shap_values.shape[1]):  # For each feature
                # Define window around current timestep
                start_idx = max(0, i - self.window_size // 2)
                end_idx = min(shap_values.shape[0], i + self.window_size // 2 + 1)
                
                # Average SHAP values within window
                windowed_shap[i, j] = np.mean(shap_values[start_idx:end_idx, j])
        
        return windowed_shap
    
    def create_shap_waterfall_plot(self, shap_values: np.ndarray,
                                  feature_names: List[str],
                                  series_name: str, horizon: str) -> plt.Figure:
        """
        Create SHAP waterfall plot.
        
        Args:
            shap_values: SHAP values for visualization
            feature_names: Names of features
            series_name: Name of time series
            horizon: Forecast horizon
            
        Returns:
            Matplotlib figure
        """
        logger.debug(f"Creating SHAP waterfall plot for {series_name} {horizon}")
        
        try:
            # Average SHAP values across timesteps
            if shap_values.ndim == 2:
                mean_shap = np.mean(shap_values, axis=0)
            else:
                mean_shap = shap_values
            
            # Create figure
            fig, ax = plt.subplots(figsize=(10, 6))
            
            # Sort by absolute SHAP value
            sorted_indices = np.argsort(np.abs(mean_shap))[::-1]
            sorted_shap = mean_shap[sorted_indices]
            sorted_features = [feature_names[i] for i in sorted_indices]
            
            # Create waterfall plot
            colors = ['red' if val < 0 else 'blue' for val in sorted_shap]
            bars = ax.barh(range(len(sorted_shap)), sorted_shap, color=colors, alpha=0.7)
            
            ax.set_yticks(range(len(sorted_features)))
            ax.set_yticklabels(sorted_features)
            ax.set_xlabel('Mean SHAP Value')
            ax.set_title(f'SHAP Feature Importance: {series_name} ({horizon})')
            ax.axvline(x=0, color='black', linestyle='-', alpha=0.3)
            
            # Add value labels on bars
            for i, (bar, val) in enumerate(zip(bars, sorted_shap)):
                ax.text(val + (0.01 if val >= 0 else -0.01), i, f'{val:.3f}',
                       ha='left' if val >= 0 else 'right', va='center')
            
            plt.tight_layout()
            return fig
            
        except Exception as e:
            logger.error(f"Error creating SHAP waterfall plot: {e}")
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.text(0.5, 0.5, f'Error creating plot: {e}', 
                   ha='center', va='center', transform=ax.transAxes)
            return fig
    
    def create_shap_beeswarm_plot(self, shap_values: np.ndarray,
                                 feature_names: List[str],
                                 series_name: str, horizon: str) -> plt.Figure:
        """
        Create SHAP beeswarm plot showing distribution of SHAP values.
        
        Args:
            shap_values: SHAP values matrix
            feature_names: Names of features
            series_name: Name of time series
            horizon: Forecast horizon
            
        Returns:
            Matplotlib figure
        """
        logger.debug(f"Creating SHAP beeswarm plot for {series_name} {horizon}")
        
        try:
            fig, ax = plt.subplots(figsize=(10, 6))
            
            # Create beeswarm-style plot
            for i, feature in enumerate(feature_names):
                if shap_values.ndim == 2 and i < shap_values.shape[1]:
                    feature_shap = shap_values[:, i]
                elif shap_values.ndim == 1 and i < len(shap_values):
                    feature_shap = [shap_values[i]]
                else:
                    continue
                
                # Add jitter for visualization
                y_pos = np.full_like(feature_shap, i) + np.random.normal(0, 0.1, len(feature_shap))
                
                # Color by SHAP value
                colors = ['red' if val < 0 else 'blue' for val in feature_shap]
                ax.scatter(feature_shap, y_pos, c=colors, alpha=0.6, s=30)
            
            ax.set_yticks(range(len(feature_names)))
            ax.set_yticklabels(feature_names)
            ax.set_xlabel('SHAP Value')
            ax.set_title(f'SHAP Value Distribution: {series_name} ({horizon})')
            ax.axvline(x=0, color='black', linestyle='-', alpha=0.3)
            
            plt.tight_layout()
            return fig
            
        except Exception as e:
            logger.error(f"Error creating SHAP beeswarm plot: {e}")
            fig, ax = plt.subplots(figsize=(10, 6))
            ax.text(0.5, 0.5, f'Error creating plot: {e}', 
                   ha='center', va='center', transform=ax.transAxes)
            return fig
    
    def create_all_shap_plots(self) -> Dict[str, Dict]:
        """Create SHAP plots for all series and horizons."""
        logger.info("Creating SHAP plots for all series")
        
        # Default feature names for XGBoost branch
        feature_names = ['chronos_forecast', 'lag_1', 'lag_2', 'lag_7', 'lag_14', 'trend_slope']
        
        shap_plots = {}
        
        for series_name, series_shap in self.shap_data.items():
            shap_plots[series_name] = {}
            
            for horizon_key, shap_values in series_shap.items():
                # Apply Window-SHAP
                windowed_shap = self.apply_window_shap(shap_values)
                
                # Create plots
                waterfall_fig = self.create_shap_waterfall_plot(
                    windowed_shap, feature_names, series_name, horizon_key
                )
                
                beeswarm_fig = self.create_shap_beeswarm_plot(
                    windowed_shap, feature_names, series_name, horizon_key
                )
                
                shap_plots[series_name][horizon_key] = {
                    'waterfall': waterfall_fig,
                    'beeswarm': beeswarm_fig
                }
        
        return shap_plots
    
    def save_shap_plots(self, output_dir: str) -> None:
        """Save all SHAP plots to files."""
        output_path = Path(output_dir) / "shap_plots"
        output_path.mkdir(parents=True, exist_ok=True)
        
        shap_plots = self.create_all_shap_plots()
        
        for series_name, series_plots in shap_plots.items():
            for horizon_key, plots in series_plots.items():
                # Save waterfall plot
                safe_series = safe_filename_part(series_name)
                safe_horizon = safe_filename_part(horizon_key)
                waterfall_filename = f"shap_waterfall_{safe_series}_{safe_horizon}.png"
                plots['waterfall'].savefig(output_path / waterfall_filename, 
                                         dpi=300, bbox_inches='tight')
                plt.close(plots['waterfall'])
                
                # Save beeswarm plot
                beeswarm_filename = f"shap_beeswarm_{safe_series}_{safe_horizon}.png"
                plots['beeswarm'].savefig(output_path / beeswarm_filename, 
                                        dpi=300, bbox_inches='tight')
                plt.close(plots['beeswarm'])
        
        logger.info(f"SHAP plots saved to {output_path}")

class EventAttributionEngine:
    """XAI Layer 3: Event attribution using AI milestone library."""
    
    def __init__(self, config):
        self.config = config
        self.event_library = self._load_event_library()
        self.attribution_threshold = config.xai.attribution_threshold
    
    def _load_event_library(self) -> List[Dict]:
        """Load AI milestone event library."""
        # Default AI milestone events
        default_events = [
            {
                "name": "ChatGPT Launch",
                "date": "2022-11-30",
                "date_range": ["2022-11-01", "2022-12-31"],
                "keywords": ["chatgpt", "openai", "conversational ai"],
                "description": "OpenAI launches ChatGPT, triggering massive public AI interest"
            },
            {
                "name": "GPT-4 Release",
                "date": "2023-03-14",
                "date_range": ["2023-03-01", "2023-04-30"],
                "keywords": ["gpt-4", "multimodal", "advanced ai"],
                "description": "GPT-4 release with multimodal capabilities"
            },
            {
                "name": "Gemini 1.5 Pro",
                "date": "2024-02-15",
                "date_range": ["2024-02-01", "2024-03-31"],
                "keywords": ["gemini", "google", "large language model"],
                "description": "Google releases Gemini 1.5 Pro with long context"
            },
            {
                "name": "Agentic AI Surge",
                "date": "2024-06-01",
                "date_range": ["2024-05-01", "2024-12-31"],
                "keywords": ["autonomous agents", "agentic ai", "ai agents"],
                "description": "Rise of autonomous AI agents and agentic systems"
            },
            {
                "name": "Transformer Architecture",
                "date": "2017-06-12",
                "date_range": ["2017-06-01", "2017-12-31"],
                "keywords": ["transformer", "attention", "neural networks"],
                "description": "Attention Is All You Need paper introduces Transformers"
            },
            {
                "name": "BERT Release",
                "date": "2018-10-11",
                "date_range": ["2018-10-01", "2018-12-31"],
                "keywords": ["bert", "bidirectional", "language model"],
                "description": "Google releases BERT, revolutionizing NLP"
            },
            {
                "name": "GPT-3 Launch",
                "date": "2020-06-11",
                "date_range": ["2020-06-01", "2020-08-31"],
                "keywords": ["gpt-3", "large language model", "few-shot"],
                "description": "OpenAI releases GPT-3 with 175B parameters"
            },
            {
                "name": "AlphaFold 2",
                "date": "2020-11-30",
                "date_range": ["2020-11-01", "2021-01-31"],
                "keywords": ["alphafold", "protein folding", "deepmind"],
                "description": "DeepMind's AlphaFold 2 solves protein folding"
            },
            {
                "name": "DALL-E 2 Release",
                "date": "2022-04-06",
                "date_range": ["2022-04-01", "2022-06-30"],
                "keywords": ["dall-e", "image generation", "text-to-image"],
                "description": "OpenAI releases DALL-E 2 for AI image generation"
            },
            {
                "name": "Stable Diffusion",
                "date": "2022-08-22",
                "date_range": ["2022-08-01", "2022-10-31"],
                "keywords": ["stable diffusion", "open source", "image generation"],
                "description": "Stability AI releases open-source Stable Diffusion"
            },
            {
                "name": "GitHub Copilot",
                "date": "2021-06-29",
                "date_range": ["2021-06-01", "2021-08-31"],
                "keywords": ["github copilot", "code generation", "programming ai"],
                "description": "GitHub launches AI-powered code completion"
            },
            {
                "name": "Claude 3 Release",
                "date": "2024-03-04",
                "date_range": ["2024-03-01", "2024-04-30"],
                "keywords": ["claude", "anthropic", "constitutional ai"],
                "description": "Anthropic releases Claude 3 family of models"
            }
        ]
        
        # Try to load from file if exists
        try:
            if Path(self.config.xai.event_library_path).exists():
                with open(self.config.xai.event_library_path, 'r') as f:
                    return json.load(f)
        except Exception as e:
            logger.warning(f"Could not load event library from file: {e}")
        
        return default_events
    
    def find_peak_timesteps(self, shap_values: np.ndarray, 
                           time_index: pd.DatetimeIndex) -> List[Tuple[datetime, float]]:
        """
        Find timesteps with peak SHAP values.
        
        Args:
            shap_values: SHAP values matrix
            time_index: Time index corresponding to SHAP values
            
        Returns:
            List of (timestamp, shap_value) tuples for peaks
        """
        if shap_values.ndim == 2:
            # Sum absolute SHAP values across features for each timestep
            timestep_importance = np.sum(np.abs(shap_values), axis=1)
        else:
            timestep_importance = np.abs(shap_values)
        
        # Find peaks above threshold
        threshold = np.percentile(timestep_importance, 80)  # Top 20% of values
        peak_indices = np.where(timestep_importance >= threshold)[0]
        
        peaks = []
        for idx in peak_indices:
            if idx < len(time_index):
                timestamp = time_index[idx]
                importance = timestep_importance[idx]
                peaks.append((timestamp, importance))
        
        return sorted(peaks, key=lambda x: x[1], reverse=True)
    
    def match_events_to_peaks(self, peaks: List[Tuple[datetime, float]]) -> List[Dict]:
        """
        Match peak timesteps to AI milestone events.
        
        Args:
            peaks: List of (timestamp, importance) tuples
            
        Returns:
            List of matched events with attribution scores
        """
        matched_events = []
        
        for timestamp, importance in peaks:
            for event in self.event_library:
                # Parse event date range
                start_date = datetime.strptime(event['date_range'][0], '%Y-%m-%d')
                end_date = datetime.strptime(event['date_range'][1], '%Y-%m-%d')
                
                # Check if peak falls within event date range
                if start_date <= timestamp <= end_date:
                    matched_events.append({
                        'event': event,
                        'peak_timestamp': timestamp,
                        'importance_score': importance,
                        'attribution_percentage': 0.0  # Will be calculated later
                    })
                    break
        
        # Calculate attribution percentages
        total_importance = sum(match['importance_score'] for match in matched_events)
        if total_importance > 0:
            for match in matched_events:
                match['attribution_percentage'] = (match['importance_score'] / total_importance) * 100
        
        return matched_events
    
    def generate_narrative(self, matched_events: List[Dict], 
                          series_name: str, horizon: str) -> str:
        """
        Generate plain-English narrative explanation.
        
        Args:
            matched_events: List of matched events with attribution
            series_name: Name of time series
            horizon: Forecast horizon
            
        Returns:
            Narrative explanation string
        """
        if not matched_events:
            return f"No significant AI milestone events were identified as major drivers for the {series_name} forecast over {horizon}."
        
        # Sort by attribution percentage
        sorted_events = sorted(matched_events, key=lambda x: x['attribution_percentage'], reverse=True)
        
        narrative_parts = [
            f"Forecast explanation for {series_name} ({horizon}):",
            ""
        ]
        
        for i, match in enumerate(sorted_events[:3]):  # Top 3 events
            event = match['event']
            percentage = match['attribution_percentage']
            
            if percentage >= self.attribution_threshold * 100:
                narrative_parts.append(
                    f"{i+1}. {event['name']} ({event['date']}): {percentage:.1f}% of forecast variance"
                )
                narrative_parts.append(f"   {event['description']}")
                narrative_parts.append("")
        
        if len(narrative_parts) <= 2:
            narrative_parts.append("No events exceeded the attribution threshold for significant influence.")
        
        return "\n".join(narrative_parts)
    
    def create_event_attribution(self, shap_data: Dict[str, Dict],
                                time_indices: Dict[str, pd.DatetimeIndex]) -> Dict[str, Dict]:
        """
        Create event attributions for all series and horizons.
        
        Args:
            shap_data: SHAP values data
            time_indices: Time indices for each series
            
        Returns:
            Dictionary of event attributions
        """
        logger.info("Creating event attributions for Layer 3 XAI")
        
        attributions = {}
        
        for series_name, series_shap in shap_data.items():
            attributions[series_name] = {}
            time_index = time_indices.get(series_name)
            
            if time_index is None:
                logger.warning(f"No time index available for {series_name}")
                continue
            
            for horizon_key, shap_values in series_shap.items():
                # Find peak timesteps
                peaks = self.find_peak_timesteps(shap_values, time_index)
                
                # Match events to peaks
                matched_events = self.match_events_to_peaks(peaks)
                
                # Generate narrative
                narrative = self.generate_narrative(matched_events, series_name, horizon_key)
                
                attributions[series_name][horizon_key] = {
                    'peaks': [(str(ts), score) for ts, score in peaks],
                    'matched_events': matched_events,
                    'narrative': narrative
                }
        
        return attributions
    
    def save_event_attributions(self, attributions: Dict[str, Dict], 
                               output_dir: str) -> None:
        """Save event attributions to files."""
        output_path = Path(output_dir) / "event_attributions"
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Save JSON data
        json_data = {}
        for series_name, series_attr in attributions.items():
            json_data[series_name] = {}
            for horizon_key, attr_data in series_attr.items():
                json_data[series_name][horizon_key] = {
                    'peaks': attr_data['peaks'],
                    'matched_events': [
                        {
                            'event_name': match['event']['name'],
                            'event_date': match['event']['date'],
                            'description': match['event']['description'],
                            'peak_timestamp': str(match['peak_timestamp']),
                            'attribution_percentage': match['attribution_percentage']
                        }
                        for match in attr_data['matched_events']
                    ],
                    'narrative': attr_data['narrative']
                }
        
        with open(output_path / "event_attributions.json", 'w') as f:
            json.dump(json_data, f, indent=2)
        
        # Save narrative text files
        for series_name, series_attr in attributions.items():
            for horizon_key, attr_data in series_attr.items():
                filename = f"narrative_{safe_filename_part(series_name)}_{safe_filename_part(horizon_key)}.txt"
                with open(output_path / filename, 'w') as f:
                    f.write(attr_data['narrative'])
        
        logger.info(f"Event attributions saved to {output_path}")

class ThreeLayerXAIPipeline:
    """Main orchestrator for the three-layer XAI pipeline."""
    
    def __init__(self, config):
        self.config = config
        self.attention_extractor = AttentionHeatmapExtractor(config)
        self.shap_analyzer = WindowSHAPAnalyzer(config)
        self.event_engine = EventAttributionEngine(config)
        
        self.results = {
            'layer1_attention': {},
            'layer2_shap': {},
            'layer3_events': {}
        }
    
    def run_full_xai_pipeline(
        self,
        chronos_results: Dict[str, Dict],
        hybrid_results: Dict[str, Dict],
        historical_time_indices: Dict[str, pd.DatetimeIndex],
        forecast_time_indices: Dict[str, pd.DatetimeIndex],
    ) -> Dict[str, Any]:
        """
        Run complete three-layer XAI pipeline.
        
        Args:
            chronos_results: Chronos forecast results with attention weights
            hybrid_results: Hybrid correction results with SHAP values
            historical_time_indices: Time indices for each series (used for Layer 1 plots)
            forecast_time_indices: Time indices for each series (used for Layer 3 attribution)
        Returns:
            Complete XAI results
        """
        logger.info("Starting three-layer XAI pipeline")
        
        # Layer 1: Attention heatmaps
        logger.info("Processing Layer 1: Attention heatmaps")
        attention_weights = self.attention_extractor.extract_attention_weights(chronos_results)
        self.results['layer1_attention'] = attention_weights
        
        # Layer 2: Window-SHAP analysis
        logger.info("Processing Layer 2: Window-SHAP analysis")
        shap_values = self.shap_analyzer.extract_shap_values(hybrid_results)
        self.results['layer2_shap'] = shap_values
        
        # Layer 3: Event attribution
        logger.info("Processing Layer 3: Event attribution")
        event_attributions = self.event_engine.create_event_attribution(
            shap_values,
            forecast_time_indices,
        )
        self.results['layer3_events'] = event_attributions
        
        logger.info("Three-layer XAI pipeline completed")
        
        return self.results
    
    def create_all_visualizations(self, time_indices: Dict[str, pd.DatetimeIndex]) -> None:
        """Create all XAI visualizations."""
        logger.info("Creating XAI visualizations")
        
        # Create attention heatmaps
        self.attention_extractor.create_all_attention_heatmaps(time_indices)
        
        # Create SHAP plots
        self.shap_analyzer.create_all_shap_plots()
    
    def save_all_results(self, output_dir: str, 
                        historical_time_indices: Dict[str, pd.DatetimeIndex]) -> None:
        """Save all XAI results and visualizations."""
        logger.info("Saving XAI results")
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Save attention heatmaps
        self.attention_extractor.save_attention_heatmaps(output_dir, historical_time_indices)
        
        # Save SHAP plots
        self.shap_analyzer.save_shap_plots(output_dir)
        
        # Save event attributions
        self.event_engine.save_event_attributions(self.results['layer3_events'], output_dir)
        
        # Save combined results
        with open(output_path / "xai_results.json", 'w') as f:
            # Convert numpy arrays to lists for JSON serialization
            json_results = {}
            for layer_name, layer_data in self.results.items():
                json_results[layer_name] = {}
                for series_name, series_data in layer_data.items():
                    json_results[layer_name][series_name] = {}
                    for horizon_key, horizon_data in series_data.items():
                        if isinstance(horizon_data, np.ndarray):
                            json_results[layer_name][series_name][horizon_key] = horizon_data.tolist()
                        elif isinstance(horizon_data, dict):
                            json_results[layer_name][series_name][horizon_key] = horizon_data
                        else:
                            json_results[layer_name][series_name][horizon_key] = str(horizon_data)
            
            json.dump(json_results, f, indent=2)
        
        logger.info(f"All XAI results saved to {output_path}")
