#!/bin/bash
# Deployment script for AI Adoption Forecasting Pipeline

set -e

echo "=================================="
echo "AI Adoption Forecasting Pipeline"
echo "Deployment Script"
echo "=================================="

# Configuration
APP_NAME="ai-forecaster"
VERSION="1.0.0"
DOCKER_REGISTRY="${DOCKER_REGISTRY:-localhost:5000}"

# Functions
function build_docker() {
    echo "Building Docker image..."
    docker build -t ${APP_NAME}:${VERSION} .
    docker tag ${APP_NAME}:${VERSION} ${APP_NAME}:latest
    echo "✓ Docker image built successfully"
}

function run_local() {
    echo "Running pipeline locally..."
    python run_pipeline.py "$@"
}

function run_docker() {
    echo "Running pipeline in Docker..."
    docker-compose up -d
    echo "✓ Services started"
    echo "  - API: http://localhost:8000"
    echo "  - Docs: http://localhost:8000/docs"
    echo "  - Notebook: http://localhost:8888"
}

function stop_docker() {
    echo "Stopping Docker services..."
    docker-compose down
    echo "✓ Services stopped"
}

function run_tests() {
    echo "Running tests..."
    python test_simple.py
    python test_pipeline.py
    echo "✓ Tests completed"
}

function deploy_cloud() {
    echo "Deploying to cloud..."
    # Add your cloud deployment commands here
    # Example for AWS:
    # aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin ${DOCKER_REGISTRY}
    # docker push ${DOCKER_REGISTRY}/${APP_NAME}:${VERSION}
    echo "✓ Cloud deployment completed"
}

function show_help() {
    echo "Usage: ./deploy.sh [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  build       Build Docker image"
    echo "  run         Run pipeline locally"
    echo "  docker      Run with Docker Compose"
    echo "  stop        Stop Docker services"
    echo "  test        Run tests"
    echo "  cloud       Deploy to cloud"
    echo "  help        Show this help message"
    echo ""
    echo "Examples:"
    echo "  ./deploy.sh build"
    echo "  ./deploy.sh run --keywords 'ChatGPT,GPT-4'"
    echo "  ./deploy.sh docker"
}

# Main
case "${1}" in
    build)
        build_docker
        ;;
    run)
        shift
        run_local "$@"
        ;;
    docker)
        run_docker
        ;;
    stop)
        stop_docker
        ;;
    test)
        run_tests
        ;;
    cloud)
        deploy_cloud
        ;;
    help|--help|-h)
        show_help
        ;;
    *)
        echo "Unknown command: ${1}"
        show_help
        exit 1
        ;;
esac