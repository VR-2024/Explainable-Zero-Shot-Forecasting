"""
Interactive Dashboard for AI Adoption Forecasting Results

Provides real-time visualization of forecasts, model performance, and XAI insights.
"""

import sys
from pathlib import Path
import json
import pandas as pd
import numpy as np
from datetime import datetime

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))

try:
    import plotly.graph_objects as go
    import plotly.express as px
    from plotly.subplots import make_subplots
    import dash
    from dash import dcc, html, Input, Output, State
    import dash_bootstrap_components as dbc
    DASH_AVAILABLE = True
except ImportError:
    DASH_AVAILABLE = False
    print("Dash not available. Install with: pip install dash dash-bootstrap-components")

class ForecastingDashboard:
    """Interactive dashboard for forecasting results."""
    
    def __init__(self, results_dir: str = "results"):
        if not DASH_AVAILABLE:
            raise ImportError("Dash is required for the dashboard")
        
        self.results_dir = Path(results_dir)
        self.app = dash.Dash(
            __name__,
            external_stylesheets=[dbc.themes.BOOTSTRAP],
            title="AI Adoption Forecasting Dashboard"
        )
        
        self.setup_layout()
        self.setup_callbacks()
    
    def load_results(self):
        """Load latest pipeline results."""
        try:
            results_file = self.results_dir / "complete_results.json"
            if results_file.exists():
                with open(results_file, 'r') as f:
                    return json.load(f)
            return None
        except Exception as e:
            print(f"Error loading results: {e}")
            return None
    
    def setup_layout(self):
        """Setup dashboard layout."""
        self.app.layout = dbc.Container([
            # Header
            dbc.Row([
                dbc.Col([
                    html.H1("🚀 AI Adoption Forecasting Dashboard", 
                           className="text-center mb-4 mt-4"),
                    html.P("Explainable Zero-Shot Forecasting using Chronos Foundation Models",
                          className="text-center text-muted mb-4")
                ])
            ]),
            
            # Status Cards
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("Pipeline Status", className="card-title"),
                            html.H2(id="status-indicator", className="text-success"),
                            html.P(id="last-run-time", className="text-muted")
                        ])
                    ])
                ], width=3),
                
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("Best Model", className="card-title"),
                            html.H2(id="best-model", className="text-primary"),
                            html.P(id="best-model-mae", className="text-muted")
                        ])
                    ])
                ], width=3),
                
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("Models Evaluated", className="card-title"),
                            html.H2(id="models-count", className="text-info"),
                            html.P("Baseline + Foundation", className="text-muted")
                        ])
                    ])
                ], width=3),
                
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("Runtime", className="card-title"),
                            html.H2(id="runtime", className="text-warning"),
                            html.P("seconds", className="text-muted")
                        ])
                    ])
                ], width=3),
            ], className="mb-4"),
            
            # Tabs for different views
            dbc.Tabs([
                # Forecasts Tab
                dbc.Tab([
                    dbc.Row([
                        dbc.Col([
                            html.Label("Select Series:"),
                            dcc.Dropdown(
                                id="series-selector",
                                options=[],
                                value=None,
                                className="mb-3"
                            )
                        ], width=6),
                        dbc.Col([
                            html.Label("Select Horizon:"),
                            dcc.Dropdown(
                                id="horizon-selector",
                                options=[
                                    {"label": "3 months", "value": "3m"},
                                    {"label": "6 months", "value": "6m"},
                                    {"label": "12 months", "value": "12m"}
                                ],
                                value="6m",
                                className="mb-3"
                            )
                        ], width=6)
                    ]),
                    dbc.Row([
                        dbc.Col([
                            dcc.Graph(id="forecast-comparison-chart")
                        ])
                    ])
                ], label="📈 Forecasts"),
                
                # Model Performance Tab
                dbc.Tab([
                    dbc.Row([
                        dbc.Col([
                            dcc.Graph(id="model-performance-chart")
                        ], width=6),
                        dbc.Col([
                            dcc.Graph(id="model-ranking-chart")
                        ], width=6)
                    ])
                ], label="🏆 Model Performance"),
                
                # XAI Tab
                dbc.Tab([
                    dbc.Row([
                        dbc.Col([
                            html.H4("Explainability Analysis", className="mb-3"),
                            html.Label("Select Series for XAI:"),
                            dcc.Dropdown(
                                id="xai-series-selector",
                                options=[],
                                value=None,
                                className="mb-3"
                            )
                        ])
                    ]),
                    dbc.Row([
                        dbc.Col([
                            html.H5("Layer 1: Attention Heatmap"),
                            dcc.Graph(id="attention-heatmap")
                        ], width=6),
                        dbc.Col([
                            html.H5("Layer 2: SHAP Analysis"),
                            dcc.Graph(id="shap-chart")
                        ], width=6)
                    ]),
                    dbc.Row([
                        dbc.Col([
                            html.H5("Layer 3: Event Attribution"),
                            html.Div(id="event-narrative", className="p-3 bg-light rounded")
                        ])
                    ])
                ], label="🔍 Explainability"),
                
                # Data Tab
                dbc.Tab([
                    dbc.Row([
                        dbc.Col([
                            html.H4("Data Summary", className="mb-3"),
                            html.Div(id="data-summary")
                        ])
                    ]),
                    dbc.Row([
                        dbc.Col([
                            dcc.Graph(id="data-trends-chart")
                        ])
                    ])
                ], label="📊 Data")
            ]),
            
            # Refresh button
            dbc.Row([
                dbc.Col([
                    dbc.Button("🔄 Refresh Data", id="refresh-button", 
                              color="primary", className="mt-3")
                ], className="text-center")
            ]),
            
            # Hidden div for storing data
            html.Div(id="results-store", style={"display": "none"})
            
        ], fluid=True)
    
    def setup_callbacks(self):
        """Setup dashboard callbacks."""
        
        @self.app.callback(
            [Output("status-indicator", "children"),
             Output("last-run-time", "children"),
             Output("best-model", "children"),
             Output("best-model-mae", "children"),
             Output("models-count", "children"),
             Output("runtime", "children"),
             Output("series-selector", "options"),
             Output("xai-series-selector", "options"),
             Output("results-store", "children")],
            [Input("refresh-button", "n_clicks")]
        )
        def update_dashboard(n_clicks):
            """Update dashboard with latest results."""
            results = self.load_results()
            
            if results is None:
                return (
                    "No Data", "Run pipeline first", "N/A", "N/A", "0", "0",
                    [], [], json.dumps({})
                )
            
            metadata = results.get('metadata', {})
            stage7 = results.get('stage7', {})
            
            # Status
            status = "✅ Complete"
            last_run = metadata.get('execution_time', 'Unknown')
            
            # Best model
            best_model = stage7.get('best_model', 'N/A')
            performance = stage7.get('performance_summary', {})
            best_mae = performance.get(best_model, 0)
            
            # Models count
            models_compared = stage7.get('models_compared', [])
            models_count = len(models_compared)
            
            # Runtime
            runtime = f"{metadata.get('runtime_seconds', 0):.1f}"
            
            # Series options
            stage2 = results.get('stage2', {})
            combined_shape = stage2.get('combined_shape', [0, 0])
            
            # Create dummy series options (would be loaded from actual data)
            series_options = [
                {"label": "Artificial Intelligence", "value": "artificial intelligence"},
                {"label": "Machine Learning", "value": "machine learning"},
                {"label": "ChatGPT", "value": "ChatGPT"}
            ]
            
            return (
                status, f"Last run: {last_run}", best_model,
                f"MAE: {best_mae:.4f}", str(models_count), runtime,
                series_options, series_options, json.dumps(results)
            )
        
        @self.app.callback(
            Output("forecast-comparison-chart", "figure"),
            [Input("series-selector", "value"),
             Input("horizon-selector", "value"),
             Input("results-store", "children")]
        )
        def update_forecast_chart(series, horizon, results_json):
            """Update forecast comparison chart."""
            if not series or not results_json:
                return go.Figure()
            
            # Create sample forecast comparison
            fig = make_subplots(
                rows=1, cols=1,
                subplot_titles=[f"Forecast Comparison: {series} ({horizon})"]
            )
            
            # Sample data
            x = list(range(int(horizon.replace('m', ''))))
            
            # Add traces for different models
            fig.add_trace(go.Scatter(
                x=x, y=np.random.random(len(x)) * 0.5 + 0.3,
                name="Chronos Base", mode='lines+markers'
            ))
            
            fig.add_trace(go.Scatter(
                x=x, y=np.random.random(len(x)) * 0.5 + 0.4,
                name="Chronos+XGBoost", mode='lines+markers'
            ))
            
            fig.add_trace(go.Scatter(
                x=x, y=np.random.random(len(x)) * 0.5 + 0.5,
                name="ARIMA", mode='lines+markers', line=dict(dash='dash')
            ))
            
            fig.update_layout(
                xaxis_title="Time Steps",
                yaxis_title="Normalized Value",
                hovermode='x unified',
                height=500
            )
            
            return fig
        
        @self.app.callback(
            Output("model-performance-chart", "figure"),
            [Input("results-store", "children")]
        )
        def update_performance_chart(results_json):
            """Update model performance chart."""
            if not results_json:
                return go.Figure()
            
            results = json.loads(results_json)
            stage7 = results.get('stage7', {})
            performance = stage7.get('performance_summary', {})
            
            if not performance:
                return go.Figure()
            
            # Create bar chart
            models = list(performance.keys())
            mae_values = list(performance.values())
            
            fig = go.Figure(data=[
                go.Bar(
                    x=models,
                    y=mae_values,
                    marker_color=['green' if i == mae_values.index(min(mae_values)) 
                                 else 'lightblue' for i in range(len(mae_values))]
                )
            ])
            
            fig.update_layout(
                title="Model Performance Comparison (MAE)",
                xaxis_title="Model",
                yaxis_title="Mean Absolute Error",
                height=400
            )
            
            return fig
    
    def run(self, host: str = "0.0.0.0", port: int = 8050, debug: bool = False):
        """Run the dashboard server."""
        print(f"Starting dashboard on http://{host}:{port}")
        self.app.run_server(host=host, port=port, debug=debug)

def main():
    """Main function to run dashboard."""
    dashboard = ForecastingDashboard()
    dashboard.run(debug=True)

if __name__ == "__main__":
    main()