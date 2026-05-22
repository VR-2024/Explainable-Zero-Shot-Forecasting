"""
REST API Server for AI Adoption Forecasting Pipeline

Provides HTTP endpoints for forecasting, model management, and results retrieval.
"""

import os
import sys
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent.parent))

from fastapi import FastAPI, HTTPException, BackgroundTasks, Query
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
import uvicorn

from src.config import Config
from src.pipeline import AIAdoptionForecaster

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI Adoption Forecasting API",
    description="REST API for explainable zero-shot forecasting of AI adoption trends",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
forecaster: Optional[AIAdoptionForecaster] = None
pipeline_status = {
    "status": "idle",
    "last_run": None,
    "last_error": None
}

# ============================================================================
# Request/Response Models
# ============================================================================

class ForecastRequest(BaseModel):
    """Request model for forecast generation."""
    keywords: List[str] = Field(
        default=["artificial intelligence", "machine learning", "ChatGPT"],
        description="Google Trends keywords to forecast"
    )
    horizons: List[int] = Field(
        default=[3, 6, 12],
        description="Forecast horizons in months"
    )
    use_cache: bool = Field(
        default=True,
        description="Whether to use cached data"
    )

class PipelineStatus(BaseModel):
    """Pipeline execution status."""
    status: str
    last_run: Optional[str]
    last_error: Optional[str]
    message: str

class ForecastResponse(BaseModel):
    """Response model for forecast results."""
    status: str
    execution_time: str
    runtime_seconds: float
    models_evaluated: List[str]
    best_model: str
    results_path: str

class HealthResponse(BaseModel):
    """Health check response."""
    status: str
    version: str
    timestamp: str

# ============================================================================
# API Endpoints
# ============================================================================

@app.get("/", response_model=HealthResponse)
async def root():
    """Root endpoint - health check."""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        timestamp=datetime.now().isoformat()
    )

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        timestamp=datetime.now().isoformat()
    )

@app.get("/status", response_model=PipelineStatus)
async def get_status():
    """Get current pipeline status."""
    return PipelineStatus(
        status=pipeline_status["status"],
        last_run=pipeline_status["last_run"],
        last_error=pipeline_status["last_error"],
        message=f"Pipeline is currently {pipeline_status['status']}"
    )

@app.post("/forecast", response_model=ForecastResponse)
async def run_forecast(
    request: ForecastRequest,
    background_tasks: BackgroundTasks
):
    """
    Run the complete forecasting pipeline.
    
    This endpoint triggers the full 7-stage pipeline execution.
    """
    global pipeline_status
    
    if pipeline_status["status"] == "running":
        raise HTTPException(
            status_code=409,
            detail="Pipeline is already running. Please wait for completion."
        )
    
    try:
        # Update status
        pipeline_status["status"] = "running"
        pipeline_status["last_error"] = None
        
        # Create configuration
        config = Config()
        config.data.trends_keywords = request.keywords
        config.model.horizons = request.horizons
        
        # Initialize forecaster
        global forecaster
        forecaster = AIAdoptionForecaster(config)
        
        # Run pipeline
        start_time = datetime.now()
        logger.info("Starting pipeline execution via API")
        
        results = forecaster.run_full_pipeline()
        
        end_time = datetime.now()
        runtime = (end_time - start_time).total_seconds()
        
        # Update status
        pipeline_status["status"] = "completed"
        pipeline_status["last_run"] = end_time.isoformat()
        
        # Prepare response
        evaluation_results = results.get('evaluation_results', {})
        stage7 = results.get('metadata', {})
        
        return ForecastResponse(
            status="success",
            execution_time=end_time.isoformat(),
            runtime_seconds=runtime,
            models_evaluated=evaluation_results.get('models_compared', []),
            best_model=stage7.get('best_model', 'N/A'),
            results_path=config.results_dir
        )
        
    except Exception as e:
        logger.error(f"Pipeline execution failed: {e}")
        pipeline_status["status"] = "failed"
        pipeline_status["last_error"] = str(e)
        
        raise HTTPException(
            status_code=500,
            detail=f"Pipeline execution failed: {str(e)}"
        )
    
    finally:
        if pipeline_status["status"] == "running":
            pipeline_status["status"] = "idle"

@app.get("/results/latest")
async def get_latest_results():
    """Get the latest pipeline execution results."""
    try:
        results_file = Path("results/complete_results.json")
        
        if not results_file.exists():
            raise HTTPException(
                status_code=404,
                detail="No results found. Run the pipeline first."
            )
        
        with open(results_file, 'r') as f:
            results = json.load(f)
        
        return JSONResponse(content=results)
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving results: {str(e)}"
        )

@app.get("/results/models")
async def get_model_performance():
    """Get model performance comparison."""
    try:
        results_file = Path("results/evaluation/evaluation_results.json")
        
        if not results_file.exists():
            raise HTTPException(
                status_code=404,
                detail="No evaluation results found."
            )
        
        with open(results_file, 'r') as f:
            results = json.load(f)
        
        # Extract performance summary
        individual_evals = results.get('individual_evaluations', {})
        
        performance = {}
        for model_name, model_results in individual_evals.items():
            mae_scores = []
            for series_results in model_results.values():
                for horizon_results in series_results.values():
                    metrics = horizon_results.get('metrics', {})
                    if 'MAE' in metrics:
                        mae_scores.append(metrics['MAE'])
            
            if mae_scores:
                performance[model_name] = {
                    'average_mae': sum(mae_scores) / len(mae_scores),
                    'min_mae': min(mae_scores),
                    'max_mae': max(mae_scores),
                    'num_forecasts': len(mae_scores)
                }
        
        return JSONResponse(content=performance)
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving model performance: {str(e)}"
        )

@app.get("/results/xai/{series_name}")
async def get_xai_results(series_name: str):
    """Get XAI results for a specific series."""
    try:
        xai_file = Path("results/xai/xai_results.json")
        
        if not xai_file.exists():
            raise HTTPException(
                status_code=404,
                detail="No XAI results found."
            )
        
        with open(xai_file, 'r') as f:
            xai_results = json.load(f)
        
        # Extract results for requested series
        series_xai = {}
        
        for layer_name, layer_data in xai_results.items():
            if series_name in layer_data:
                series_xai[layer_name] = layer_data[series_name]
        
        if not series_xai:
            raise HTTPException(
                status_code=404,
                detail=f"No XAI results found for series: {series_name}"
            )
        
        return JSONResponse(content=series_xai)
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving XAI results: {str(e)}"
        )

@app.get("/config")
async def get_config():
    """Get current pipeline configuration."""
    config = Config()
    
    return JSONResponse(content={
        "data": {
            "trends_keywords": config.data.trends_keywords,
            "arxiv_categories": config.data.arxiv_categories,
            "trends_timeframe": config.data.trends_timeframe
        },
        "model": {
            "chronos_model": config.model.chronos_model,
            "horizons": config.model.horizons,
            "context_length": config.model.chronos_context_length
        },
        "evaluation": {
            "metrics": config.evaluation.metrics,
            "test_size": config.evaluation.test_size
        }
    })

@app.get("/models/available")
async def get_available_models():
    """Get list of available forecasting models."""
    return JSONResponse(content={
        "baseline_models": [
            "ARIMA",
            "Prophet",
            "LSTM",
            "Transformer",
            "XGBoost"
        ],
        "foundation_models": [
            "Chronos T5-Small",
            "Chronos T5-Base",
            "Chronos T5-Large"
        ],
        "hybrid_models": [
            "Chronos + ARIMA",
            "Chronos + XGBoost"
        ]
    })

@app.get("/data/keywords")
async def get_available_keywords():
    """Get list of available Google Trends keywords."""
    return JSONResponse(content={
        "ai_keywords": [
            "artificial intelligence",
            "machine learning",
            "deep learning",
            "ChatGPT",
            "generative AI",
            "large language model",
            "neural networks",
            "computer vision",
            "natural language processing"
        ],
        "arxiv_categories": [
            "cs.AI",
            "cs.LG",
            "cs.CL",
            "cs.CV",
            "cs.NE"
        ]
    })

@app.get("/events")
async def get_ai_events():
    """Get AI milestone events for attribution."""
    try:
        events_file = Path("data/ai_events.json")
        
        if not events_file.exists():
            raise HTTPException(
                status_code=404,
                detail="AI events library not found."
            )
        
        with open(events_file, 'r') as f:
            events = json.load(f)
        
        return JSONResponse(content=events)
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error retrieving AI events: {str(e)}"
        )

@app.delete("/cache")
async def clear_cache():
    """Clear cached data."""
    try:
        cache_dir = Path("data/cache")
        
        if cache_dir.exists():
            import shutil
            shutil.rmtree(cache_dir)
            cache_dir.mkdir(parents=True, exist_ok=True)
            
            return JSONResponse(content={
                "status": "success",
                "message": "Cache cleared successfully"
            })
        else:
            return JSONResponse(content={
                "status": "success",
                "message": "No cache to clear"
            })
            
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error clearing cache: {str(e)}"
        )

# ============================================================================
# Server Startup
# ============================================================================

def start_server(host: str = "0.0.0.0", port: int = 8000):
    """Start the API server."""
    logger.info(f"Starting AI Adoption Forecasting API on {host}:{port}")
    
    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info",
        access_log=True
    )

if __name__ == "__main__":
    # Get configuration from environment
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "8000"))
    
    start_server(host, port)