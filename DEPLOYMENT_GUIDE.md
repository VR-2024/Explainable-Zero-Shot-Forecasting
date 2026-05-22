# 🚀 Deployment Guide

Complete guide for deploying the AI Adoption Forecasting Pipeline in various environments.

---

## 📋 Table of Contents

1. [Quick Start](#quick-start)
2. [Local Development](#local-development)
3. [Docker Deployment](#docker-deployment)
4. [API Server](#api-server)
5. [Dashboard](#dashboard)
6. [Cloud Deployment](#cloud-deployment)
7. [Production Considerations](#production-considerations)

---

## 🏃 Quick Start

### Prerequisites
- Python 3.10+
- 8GB RAM minimum (16GB recommended)
- GPU optional (for full Chronos T5-Large)

### Installation
```bash
# Clone repository
git clone <repository-url>
cd ai-forecasting-pipeline

# Install dependencies
pip install -r requirements.txt

# Run pipeline
python run_pipeline.py
```

---

## 💻 Local Development

### Setup Development Environment

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install pytest pytest-cov flake8 black isort
```

### Run Tests

```bash
# Run simple tests
python test_simple.py

# Run full pipeline test
python test_pipeline.py

# Run minimal pipeline
python run_minimal_pipeline.py

# Run complete demo
python demo_complete_pipeline.py
```

### Configuration

Edit `src/config.py` or create a custom configuration:

```python
from src.config import Config

config = Config()
config.data.trends_keywords = ["ChatGPT", "GPT-4", "Claude"]
config.model.horizons = [3, 6, 12]
config.device = "cuda"  # or "cpu"
```

---

## 🐳 Docker Deployment

### Build Docker Image

```bash
# Build image
docker build -t ai-forecaster:latest .

# Or use deployment script
./deploy.sh build
```

### Run with Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Services Available

- **Forecaster**: Main pipeline execution
- **API**: REST API on port 8000
- **Notebook**: Jupyter Lab on port 8888

### Docker Commands

```bash
# Run pipeline in container
docker run -v $(pwd)/data:/app/data -v $(pwd)/results:/app/results \
  ai-forecaster:latest python run_pipeline.py

# Interactive shell
docker run -it ai-forecaster:latest /bin/bash

# Check logs
docker logs ai-forecaster
```

---

## 🌐 API Server

### Start API Server

```bash
# Using Python
python -m src.api.server

# Using Docker
docker-compose up api

# Using deployment script
./deploy.sh docker
```

### API Endpoints

**Base URL**: `http://localhost:8000`

#### Health Check
```bash
curl http://localhost:8000/health
```

#### Run Forecast
```bash
curl -X POST http://localhost:8000/forecast \
  -H "Content-Type: application/json" \
  -d '{
    "keywords": ["artificial intelligence", "machine learning"],
    "horizons": [3, 6, 12],
    "use_cache": true
  }'
```

#### Get Results
```bash
curl http://localhost:8000/results/latest
```

#### Get Model Performance
```bash
curl http://localhost:8000/results/models
```

#### Get XAI Results
```bash
curl http://localhost:8000/results/xai/artificial%20intelligence
```

### API Documentation

Interactive API documentation available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

---

## 📊 Dashboard

### Start Dashboard

```bash
# Install dashboard dependencies
pip install dash dash-bootstrap-components

# Run dashboard
python src/visualization/dashboard.py

# Or with Docker
docker-compose up dashboard
```

### Access Dashboard

Open browser to: `http://localhost:8050`

### Dashboard Features

- **Real-time Status**: Pipeline execution status
- **Forecast Visualization**: Interactive forecast charts
- **Model Comparison**: Performance metrics
- **XAI Insights**: Attention heatmaps, SHAP plots, event attribution
- **Data Explorer**: Raw data visualization

---

## ☁️ Cloud Deployment

### AWS Deployment

#### Using EC2

```bash
# Launch EC2 instance (Ubuntu 22.04, t3.xlarge or larger)
# SSH into instance
ssh -i your-key.pem ubuntu@your-instance-ip

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Clone repository
git clone <repository-url>
cd ai-forecasting-pipeline

# Run with Docker Compose
docker-compose up -d
```

#### Using ECS (Elastic Container Service)

```bash
# Build and push to ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

docker tag ai-forecaster:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/ai-forecaster:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/ai-forecaster:latest

# Create ECS task definition and service
# (Use AWS Console or CLI)
```

### Google Cloud Platform

#### Using Cloud Run

```bash
# Build and push to GCR
gcloud builds submit --tag gcr.io/PROJECT-ID/ai-forecaster

# Deploy to Cloud Run
gcloud run deploy ai-forecaster \
  --image gcr.io/PROJECT-ID/ai-forecaster \
  --platform managed \
  --region us-central1 \
  --memory 8Gi \
  --cpu 4
```

### Azure Deployment

#### Using Azure Container Instances

```bash
# Login to Azure
az login

# Create resource group
az group create --name ai-forecaster-rg --location eastus

# Create container instance
az container create \
  --resource-group ai-forecaster-rg \
  --name ai-forecaster \
  --image ai-forecaster:latest \
  --cpu 4 \
  --memory 8 \
  --ports 8000 8050
```

---

## 🔒 Production Considerations

### Security

1. **API Authentication**
   ```python
   # Add to src/api/server.py
   from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
   
   security = HTTPBearer()
   
   @app.post("/forecast")
   async def run_forecast(
       credentials: HTTPAuthorizationCredentials = Depends(security)
   ):
       # Validate token
       pass
   ```

2. **Environment Variables**
   ```bash
   # Create .env file
   API_KEY=your-secret-key
   DATABASE_URL=postgresql://...
   REDIS_URL=redis://...
   ```

3. **HTTPS/TLS**
   - Use reverse proxy (nginx, Caddy)
   - Configure SSL certificates
   - Enable HTTPS redirects

### Performance Optimization

1. **Caching**
   - Redis for API responses
   - File system cache for data
   - Model result caching

2. **Async Processing**
   - Celery for background tasks
   - RabbitMQ/Redis as message broker
   - Separate worker processes

3. **Database**
   - PostgreSQL for results storage
   - TimescaleDB for time series data
   - MongoDB for unstructured data

### Monitoring

1. **Logging**
   ```python
   # Configure structured logging
   import logging
   import json
   
   logging.basicConfig(
       level=logging.INFO,
       format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
       handlers=[
           logging.FileHandler('logs/app.log'),
           logging.StreamHandler()
       ]
   )
   ```

2. **Metrics**
   - Prometheus for metrics collection
   - Grafana for visualization
   - Custom metrics for model performance

3. **Alerting**
   - PagerDuty/Opsgenie integration
   - Email/Slack notifications
   - Threshold-based alerts

### Scaling

1. **Horizontal Scaling**
   - Kubernetes deployment
   - Load balancer (nginx, HAProxy)
   - Auto-scaling based on load

2. **Vertical Scaling**
   - GPU instances for Chronos
   - High-memory instances for data processing
   - SSD storage for fast I/O

### Backup & Recovery

1. **Data Backup**
   ```bash
   # Automated backup script
   #!/bin/bash
   DATE=$(date +%Y%m%d)
   tar -czf backup-$DATE.tar.gz data/ results/
   aws s3 cp backup-$DATE.tar.gz s3://your-bucket/backups/
   ```

2. **Disaster Recovery**
   - Multi-region deployment
   - Database replication
   - Regular backup testing

---

## 📝 Environment Variables

```bash
# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
API_KEY=your-secret-key

# Model Configuration
CHRONOS_MODEL=amazon/chronos-t5-large
DEVICE=cuda
BATCH_SIZE=32

# Data Configuration
TRENDS_API_KEY=your-trends-key
ARXIV_API_KEY=your-arxiv-key

# Storage Configuration
RESULTS_DIR=/app/results
CACHE_DIR=/app/data/cache

# Monitoring
LOG_LEVEL=INFO
SENTRY_DSN=your-sentry-dsn
```

---

## 🔧 Troubleshooting

### Common Issues

1. **Out of Memory**
   - Reduce batch size
   - Use smaller Chronos model
   - Increase system memory

2. **GPU Not Detected**
   ```bash
   # Check CUDA availability
   python -c "import torch; print(torch.cuda.is_available())"
   
   # Install CUDA toolkit
   # Follow: https://developer.nvidia.com/cuda-downloads
   ```

3. **API Connection Refused**
   - Check firewall settings
   - Verify port availability
   - Check service logs

4. **Slow Performance**
   - Enable caching
   - Use GPU acceleration
   - Optimize data loading

---

## 📞 Support

For issues and questions:
- GitHub Issues: <repository-url>/issues
- Documentation: <repository-url>/wiki
- Email: support@example.com

---

## 📄 License

This project is licensed under the MIT License - see LICENSE file for details.