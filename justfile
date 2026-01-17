# MedGemma POC - Task Runner
# https://github.com/casey/just

set dotenv-load

# Default recipe - show available commands
default:
    @just --list

# ============================================
# Development
# ============================================

# Start both frontend and backend in parallel
dev:
    #!/usr/bin/env bash
    trap 'kill 0' EXIT
    just backend &
    just frontend &
    wait

# Start frontend dev server
frontend:
    cd frontend && bun dev

# Start backend dev server
backend:
    cd backend && uv run fastapi dev src/main.py --port 8000

# Start ML service (if running separately)
ml:
    cd ml && uv run python -m inference.server

# ============================================
# Setup
# ============================================

# Initial project setup
setup:
    ./scripts/setup.sh

# Install frontend dependencies
frontend-install:
    cd frontend && bun install

# Install backend dependencies
backend-install:
    cd backend && uv sync

# Install ML dependencies
ml-install:
    cd ml && uv sync

# Install all dependencies
install: frontend-install backend-install ml-install

# ============================================
# Testing
# ============================================

# Run all tests
test: test-frontend test-backend test-ml

# Run frontend tests
test-frontend:
    cd frontend && bun test

# Run backend tests
test-backend:
    cd backend && uv run pytest

# Run ML tests (unit only, no GPU required)
test-ml:
    cd ml && uv run pytest -m "not gpu"

# Run tests with coverage
test-coverage:
    cd backend && uv run pytest --cov=src --cov-report=html
    cd ml && uv run pytest --cov=. --cov-report=html -m "not gpu"

# ============================================
# Linting & Formatting
# ============================================

# Lint all code
lint: lint-frontend lint-backend lint-ml

# Lint frontend
lint-frontend:
    cd frontend && bun run lint

# Lint backend
lint-backend:
    cd backend && uv run ruff check src tests

# Lint ML code
lint-ml:
    cd ml && uv run ruff check .

# Format all code
format: format-frontend format-backend format-ml

# Format frontend
format-frontend:
    cd frontend && bun run format

# Format backend
format-backend:
    cd backend && uv run ruff format src tests

# Format ML code
format-ml:
    cd ml && uv run ruff format .

# Type check
typecheck:
    cd frontend && bun run check
    cd backend && uv run mypy src

# ============================================
# Build
# ============================================

# Build frontend for production
build-frontend:
    cd frontend && bun run build

# Build all Docker images
build-docker:
    docker compose -f docker/docker-compose.yml build

# ============================================
# Docker
# ============================================

# Start all services via Docker
docker-up:
    docker compose -f docker/docker-compose.yml up -d

# Stop all Docker services
docker-down:
    docker compose -f docker/docker-compose.yml down

# View Docker logs
docker-logs:
    docker compose -f docker/docker-compose.yml logs -f

# ============================================
# Database
# ============================================

# Reset local database
db-reset:
    rm -f backend/data/medgemma.db
    cd backend && uv run python -c "from src.db import init_db; init_db()"

# ============================================
# Utilities
# ============================================

# Download sample medical images for testing
download-samples:
    ./scripts/download_samples.sh

# Run model evaluation
eval:
    cd ml && uv run python -m evaluation.run

# Clean build artifacts
clean:
    rm -rf frontend/dist frontend/node_modules/.vite
    rm -rf backend/.pytest_cache backend/.ruff_cache
    rm -rf ml/.pytest_cache ml/.ruff_cache
    find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true

# Deep clean (including dependencies)
clean-all: clean
    rm -rf frontend/node_modules
    rm -rf backend/.venv
    rm -rf ml/.venv

# Show environment info
info:
    @echo "=== System ==="
    @uname -a
    @echo ""
    @echo "=== Bun ==="
    @bun --version
    @echo ""
    @echo "=== UV ==="
    @uv --version
    @echo ""
    @echo "=== Python ==="
    @uv run python --version
    @echo ""
    @echo "=== GPU ==="
    @python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA: {torch.cuda.is_available()}'); print(f'MPS: {torch.backends.mps.is_available()}')" 2>/dev/null || echo "PyTorch not installed"
