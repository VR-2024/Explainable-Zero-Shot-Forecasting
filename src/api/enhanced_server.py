"""
Enhanced REST API Server with WebSocket Support for Real-time Updates

Provides comprehensive HTTP endpoints and WebSocket connections for
real-time pipeline monitoring and forecasting results.
"""

import os
import sys
import json
import logging
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import uuid

sys.path.append(str(Path(__file__).parent.parent.parent))

from fastapi import FastAPI, HTTPException, BackgroundTasks, WebSocket, WebSocketDisconnect
from fastapi.responses import JSONResponse, FileResponse, StreamingResponse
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
    title="AI Adoption Forecasting API - Enhanced",
    description="Real-time forecasting API with WebSocket support",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
active_connections: List[WebSocket] = []
pipeline_jobs: Dict[str, Dict] = {}
forecaster: Optional[AIAdoptionForecaster] = None

# ============================================================================
# Pydantic Models
# ============================================================================

class ForecastRequest(BaseModel):
    """Enhanced forecast request with all options."""
    keywords: List[str] = Field(
        default=["artificial intelligence", "machine learning", "ChatGPT"],
        description="Google Trends keywords"
    )
    arxiv_categories: List[str] = Field(
        default=["cs.AI", "cs.LG", "cs.CL"],
        description="arXiv categories"
    )
    horizons: List[int] = Field(default=[3, 6, 12])
    start_date: str = Field(default="2020-01-01")
    end_date: str = Field(default="2024-12-31")
    model_type: str = Field(default="chronos-small")
    include_xai: bool = Field(default=True)
    include_hybrid: bool = Field(default=True)

class JobResponse(BaseModel):
    """Job creation response."""
    job_id: str
    status: str
    message: str
    created_at: str
    websocket_url: str

class JobStatus(BaseModel):
    """Job status with progress."""
    job_id: str
    status: str  # pending, running, completed, failed
    progress: float  # 0.0 to 1.0
    current_stage: str
    message: str
    created_at: str
    completed_at: Optional[str] = None
    results_available: bool = False
    error: Optional[str] = None

class TimeSeriesData(BaseModel):
    """Time series data point."""
    timestamp: str
    value: float
    series_name: str

class ForecastPoint(BaseModel):
    """Single forecast point with confidence intervals."""
    timestamp: str
    median: float
    lower_bound: float
    upper_bound: float
    model: str

class ModelPerformance(BaseModel):
    """Model performance metrics."""
    model_name: str
    mae: float
    rmse: float
    mape: float
    r2: float
    rank: int

# ============================================================================
# WebSocket Connection Manager
# ============================================================================

class ConnectionManager:
    """Manages WebSocket connections for real-time updates."""
    
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}
    
    async def connect(self, websocket: WebSocket, job_id: str):
        """Connect a client to a specific job."""
        await websocket.accept()
        if job_id not in self.active_connections:
            self.active_connections[job_id] = []
        self.active_connections[job_id].append(websocket)
        logger.info(f"Client connected to job {job_id}")
    
    def disconnect(self, websocket: WebSocket, job_id: str):
        """Disconnect a client."""
        if job_id in self.active_connections:
            self.active_connections[job_id].remove(websocket)
            logger.info(f"Client disconnected from job {job_id}")
    
    async def send_update(self, job_id: str, message: dict):
        """Send update to all clients watching a job."""
        if job_id in self.active_connections:
            dead_connections = []
            for connection in self.active_connections[job_id]:
                try:
                    await connection.send_json(message)
                except:
                    dead_connections.append(connection)
            
            # Remove dead connections
            for conn in dead_connections:
                self.active_connections[job_id].remove(conn)
    
    async def broadcast(self, message: dict):
        """Broadcast to all connected clients."""
        for job_connections in self.active_connections.values():
            for connection in job_connections:
                try:
                    await connection.send_json(message)
                except:
                    pass

manager = ConnectionManager()

# ============================================================================
# API Endpoints
# ============================================================================

@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "AI Adoption Forecasting API",
        "version": "2.0.0",
        "status": "operational",
        "features": [
            "Real-time WebSocket updates",
            "Multi-model forecasting",
            "XAI integration",
            "Hybrid correction",
            "Performance benchmarking"
        ],
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "forecast": "/forecast",
            "websocket": "/ws/{job_id}"
        }
    }

@app.get("/health")
async def health_check():
    """Health check with component status."""
    return {
        "status": "healthy",
        "version": "2.0.0",
        "timestamp": datetime.now().isoformat(),
        "components": {
            "api": "operational",
            "forecaster": "ready" if forecaster else "initializing",
            "websocket": "operational",
            "active_jobs": len(pipeline_jobs),
            "active_connections": sum(len(conns) for conns in manager.active_connections.values())
        }
    }

@app.post("/forecast", response_model=JobResponse)
async def create_forecast_job(
    request: ForecastRequest,
    background_tasks: BackgroundTasks
):
    """Create a new forecast job with real-time updates."""
    
    # Generate job ID
    job_id = str(uuid.uuid4())[:8]
    
    # Initialize job status
    job_info = {
        "job_id": job_id,
        "status": "pending",
        "progress": 0.0,
        "current_stage": "Initializing",
        "message": "Job created, waiting to start",
        "created_at": datetime.now().isoformat(),
        "request": request.dict()
    }
    
    pipeline_jobs[job_id] = job_info
    
    # Start background task
    background_tasks.add_task(run_pipeline_job, job_id, request)
    
    return JobResponse(
        job_id=job_id,
        status="pending",
        message="Forecast job created successfully",
        created_at=job_info["created_at"],
        websocket_url=f"/ws/{job_id}"
    )

@app.get("/jobs")
async def list_jobs():
    """List all jobs."""
    jobs = []
    for job_id, job_info in pipeline_jobs.items():
        jobs.append({
            "job_id": job_id,
            "status": job_info["status"],
            "progress": job_info["progress"],
            "created_at": job_info["created_at"],
            "current_stage": job_info.get("current_stage", "Unknown")
        })
    
    # Sort by creation time (newest first)
    jobs.sort(key=lambda x: x["created_at"], reverse=True)
    return {"jobs": jobs, "total": len(jobs)}

@app.get("/jobs/{job_id}/status", response_model=JobStatus)
async def get_job_status(job_id: str):
    """Get detailed job status."""
    if job_id not in pipeline_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job_info = pipeline_jobs[job_id]
    return JobStatus(
        job_id=job_id,
        status=job_info["status"],
        progress=job_info["progress"],
        current_stage=job_info.get("current_stage", "Unknown"),
        message=job_info["message"],
        created_at=job_info["created_at"],
        completed_at=job_info.get("completed_at"),
        results_available=job_info["status"] == "completed",
        error=job_info.get("error")
    )

@app.get("/jobs/{job_id}/results")
async def get_job_results(job_id: str):
    """Get complete job results."""
    if job_id not in pipeline_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job_info = pipeline_jobs[job_id]
    
    if job_info["status"] != "completed":
        raise HTTPException(
            status_code=400,
            detail=f"Job not completed. Status: {job_info['status']}"
        )
    
    # Load results
    results_file = Path(f"results/{job_id}/complete_results.json")
    if not results_file.exists():
        raise HTTPException(status_code=404, detail="Results file not found")
    
    with open(results_file, 'r') as f:
        results = json.load(f)
    
    return results

@app.get("/jobs/{job_id}/forecasts")
async def get_job_forecasts(job_id: str, series: Optional[str] = None):
    """Get forecast data for visualization."""
    if job_id not in pipeline_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Load forecast data
    forecasts_file = Path(f"results/{job_id}/forecasts/chronos_forecasts.json")
    if not forecasts_file.exists():
        raise HTTPException(status_code=404, detail="Forecasts not found")
    
    with open(forecasts_file, 'r') as f:
        forecasts = json.load(f)
    
    # Filter by series if specified
    if series:
        if series not in forecasts:
            raise HTTPException(status_code=404, detail=f"Series '{series}' not found")
        forecasts = {series: forecasts[series]}
    
    return forecasts

@app.get("/jobs/{job_id}/performance")
async def get_job_performance(job_id: str):
    """Get model performance comparison."""
    if job_id not in pipeline_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Load evaluation results
    eval_file = Path(f"results/{job_id}/evaluation/evaluation_results.json")
    if not eval_file.exists():
        raise HTTPException(status_code=404, detail="Evaluation results not found")
    
    with open(eval_file, 'r') as f:
        evaluation = json.load(f)
    
    # Extract performance summary
    performance = []
    individual_evals = evaluation.get('individual_evaluations', {})
    
    for rank, (model_name, model_results) in enumerate(individual_evals.items(), 1):
        mae_scores = []
        rmse_scores = []
        mape_scores = []
        r2_scores = []
        
        for series_results in model_results.values():
            for horizon_results in series_results.values():
                metrics = horizon_results.get('metrics', {})
                if 'MAE' in metrics:
                    mae_scores.append(metrics['MAE'])
                if 'RMSE' in metrics:
                    rmse_scores.append(metrics['RMSE'])
                if 'MAPE' in metrics:
                    mape_scores.append(metrics['MAPE'])
                if 'R2' in metrics:
                    r2_scores.append(metrics['R2'])
        
        if mae_scores:
            performance.append({
                "model_name": model_name,
                "mae": sum(mae_scores) / len(mae_scores),
                "rmse": sum(rmse_scores) / len(rmse_scores) if rmse_scores else 0,
                "mape": sum(mape_scores) / len(mape_scores) if mape_scores else 0,
                "r2": sum(r2_scores) / len(r2_scores) if r2_scores else 0,
                "rank": rank
            })
    
    # Sort by MAE (lower is better)
    performance.sort(key=lambda x: x["mae"])
    
    return {"models": performance, "best_model": performance[0]["model_name"] if performance else None}

@app.get("/jobs/{job_id}/xai")
async def get_job_xai(job_id: str, series: Optional[str] = None):
    """Get XAI results."""
    if job_id not in pipeline_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Load XAI results
    xai_file = Path(f"results/{job_id}/xai/xai_results.json")
    if not xai_file.exists():
        raise HTTPException(status_code=404, detail="XAI results not found")
    
    with open(xai_file, 'r') as f:
        xai_results = json.load(f)
    
    # Filter by series if specified
    if series:
        filtered_xai = {}
        for layer_name, layer_data in xai_results.items():
            if series in layer_data:
                filtered_xai[layer_name] = {series: layer_data[series]}
        
        if not filtered_xai:
            raise HTTPException(status_code=404, detail=f"XAI results for '{series}' not found")
        
        return filtered_xai
    
    return xai_results

@app.get("/jobs/{job_id}/summary")
async def get_job_summary(job_id: str):
    """Get executive summary of results."""
    if job_id not in pipeline_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job_info = pipeline_jobs[job_id]
    
    if job_info["status"] != "completed":
        return {
            "job_id": job_id,
            "status": job_info["status"],
            "message": "Job not completed yet"
        }
    
    # Load results
    results_file = Path(f"results/{job_id}/complete_results.json")
    if results_file.exists():
        with open(results_file, 'r') as f:
            results = json.load(f)
        
        stage7 = results.get('stage7', {})
        metadata = results.get('metadata', {})
        
        return {
            "job_id": job_id,
            "status": "completed",
            "execution_time": metadata.get('runtime_seconds', 0),
            "best_model": stage7.get('best_model', 'N/A'),
            "models_evaluated": len(stage7.get('models_compared', [])),
            "performance_summary": stage7.get('performance_summary', {}),
            "data_points": results.get('stage2', {}).get('train_samples', 0),
            "forecast_horizons": results.get('stage4', {}).get('horizons', [])
        }
    
    raise HTTPException(status_code=404, detail="Results not found")

@app.delete("/jobs/{job_id}")
async def delete_job(job_id: str):
    """Delete a job and its results."""
    if job_id not in pipeline_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Remove from memory
    del pipeline_jobs[job_id]
    
    # Remove results directory
    results_dir = Path(f"results/{job_id}")
    if results_dir.exists():
        import shutil
        shutil.rmtree(results_dir)
    
    return {"message": "Job deleted successfully", "job_id": job_id}

@app.get("/config")
async def get_default_config():
    """Get default configuration."""
    config = Config()
    return {
        "data": {
            "trends_keywords": config.data.trends_keywords,
            "arxiv_categories": config.data.arxiv_categories,
            "timeframe": config.data.trends_timeframe
        },
        "models": {
            "chronos_model": config.model.chronos_model,
            "horizons": config.model.horizons,
            "context_length": config.model.chronos_context_length
        },
        "evaluation": {
            "metrics": config.evaluation.metrics,
            "test_size": config.evaluation.test_size
        }
    }

@app.get("/models/available")
async def get_available_models():
    """Get list of available models."""
    return {
        "baseline": [
            {"name": "ARIMA", "type": "statistical", "description": "Auto-regressive Integrated Moving Average"},
            {"name": "Prophet", "type": "statistical", "description": "Facebook's forecasting tool"},
            {"name": "LSTM", "type": "deep_learning", "description": "Long Short-Term Memory network"},
            {"name": "Transformer", "type": "deep_learning", "description": "Attention-based model"},
            {"name": "XGBoost", "type": "machine_learning", "description": "Gradient boosting"}
        ],
        "foundation": [
            {"name": "chronos-small", "model": "amazon/chronos-t5-small", "parameters": "20M"},
            {"name": "chronos-base", "model": "amazon/chronos-t5-base", "parameters": "200M"},
            {"name": "chronos-large", "model": "amazon/chronos-t5-large", "parameters": "710M"}
        ],
        "hybrid": [
            {"name": "Chronos+ARIMA", "description": "Chronos with ARIMA residual correction"},
            {"name": "Chronos+XGBoost", "description": "Chronos with XGBoost residual correction"}
        ]
    }

# ============================================================================
# WebSocket Endpoint
# ============================================================================

@app.websocket("/ws/{job_id}")
async def websocket_endpoint(websocket: WebSocket, job_id: str):
    """WebSocket endpoint for real-time job updates."""
    await manager.connect(websocket, job_id)
    
    try:
        # Send initial status
        if job_id in pipeline_jobs:
            await websocket.send_json({
                "type": "status",
                "data": pipeline_jobs[job_id]
            })
        
        # Keep connection alive and listen for messages
        while True:
            data = await websocket.receive_text()
            
            # Handle client messages (e.g., ping)
            if data == "ping":
                await websocket.send_json({"type": "pong"})
            
    except WebSocketDisconnect:
        manager.disconnect(websocket, job_id)
        logger.info(f"WebSocket disconnected for job {job_id}")

# ============================================================================
# Background Tasks
# ============================================================================

async def update_job_status(job_id: str, status: str, progress: float, 
                           stage: str, message: str, error: str = None):
    """Update job status and notify WebSocket clients."""
    if job_id not in pipeline_jobs:
        return
    
    pipeline_jobs[job_id].update({
        "status": status,
        "progress": progress,
        "current_stage": stage,
        "message": message
    })
    
    if status == "completed":
        pipeline_jobs[job_id]["completed_at"] = datetime.now().isoformat()
    
    if error:
        pipeline_jobs[job_id]["error"] = error
    
    # Send WebSocket update
    await manager.send_update(job_id, {
        "type": "progress",
        "data": pipeline_jobs[job_id]
    })

async def run_pipeline_job(job_id: str, request: ForecastRequest):
    """Run the complete pipeline as a background job."""
    try:
        await update_job_status(job_id, "running", 0.05, "Stage 1", "Initializing pipeline...")
        
        # Create custom config
        config = Config()
        config.data.trends_keywords = request.keywords
        config.data.arxiv_categories = request.arxiv_categories
        config.model.horizons = request.horizons
        config.data.trends_timeframe = f"{request.start_date} {request.end_date}"
        config.data.arxiv_start_date = request.start_date
        config.data.arxiv_end_date = request.end_date
        
        # Set model type
        model_map = {
            "chronos-small": "amazon/chronos-t5-small",
            "chronos-base": "amazon/chronos-t5-base",
            "chronos-large": "amazon/chronos-t5-large"
        }
        config.model.chronos_model = model_map.get(request.model_type, "amazon/chronos-t5-small")
        
        # Set results directory
        config.results_dir = f"results/{job_id}"
        Path(config.results_dir).mkdir(parents=True, exist_ok=True)
        
        # Initialize forecaster
        forecaster = AIAdoptionForecaster(config)
        
        # Run pipeline with progress updates
        await update_job_status(job_id, "running", 0.1, "Stage 1", "Ingesting data from Google Trends and arXiv...")
        
        # Execute full pipeline
        results = forecaster.run_full_pipeline()
        
        # Save results
        with open(f"{config.results_dir}/complete_results.json", 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        await update_job_status(job_id, "completed", 1.0, "Complete", "Pipeline execution completed successfully")
        
        # Send completion notification
        await manager.send_update(job_id, {
            "type": "completed",
            "data": {
                "job_id": job_id,
                "message": "Forecast completed",
                "results_url": f"/jobs/{job_id}/results"
            }
        })
        
    except Exception as e:
        logger.error(f"Job {job_id} failed: {e}")
        await update_job_status(job_id, "failed", 0.0, "Failed", f"Error: {str(e)}", error=str(e))
        
        await manager.send_update(job_id, {
            "type": "error",
            "data": {
                "job_id": job_id,
                "error": str(e)
            }
        })

# ============================================================================
# Server Startup
# ============================================================================

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Enhanced AI Forecasting API")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload")
    
    args = parser.parse_args()
    
    logger.info(f"Starting Enhanced API on {args.host}:{args.port}")
    
    uvicorn.run(
        "enhanced_server:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        log_level="info"
    )
