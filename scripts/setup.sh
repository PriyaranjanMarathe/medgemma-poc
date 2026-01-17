#!/usr/bin/env bash
# MedGemma POC - Setup Script
# Run this once to initialize the project

set -e

echo "🚀 Setting up MedGemma POC..."

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check for required tools
check_tool() {
    if ! command -v $1 &> /dev/null; then
        echo -e "${RED}❌ $1 is not installed${NC}"
        echo "   Install from: $2"
        exit 1
    else
        echo -e "${GREEN}✓${NC} $1 found"
    fi
}

echo ""
echo "Checking prerequisites..."
check_tool "bun" "https://bun.sh"
check_tool "uv" "https://docs.astral.sh/uv/"
check_tool "just" "https://github.com/casey/just (optional but recommended)"

# Create data directories
echo ""
echo "Creating data directories..."
mkdir -p data/raw data/processed data/samples
mkdir -p backend/data

# Copy env file if not exists
if [ ! -f .env ]; then
    echo "Creating .env from .env.example..."
    cp .env.example .env
    echo -e "${YELLOW}⚠️  Please edit .env and add your HF_TOKEN${NC}"
fi

# Install frontend dependencies
echo ""
echo "Installing frontend dependencies..."
cd frontend
bun install
cd ..

# Install backend dependencies
echo ""
echo "Installing backend dependencies..."
cd backend
uv sync
cd ..

# Install ML dependencies (optional, can be slow)
echo ""
read -p "Install ML dependencies? This includes PyTorch and may take a while. (y/N) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Installing ML dependencies..."
    cd ml
    uv sync
    cd ..
fi

# Done
echo ""
echo -e "${GREEN}✅ Setup complete!${NC}"
echo ""
echo "Next steps:"
echo "  1. Edit .env and add your Hugging Face token (HF_TOKEN)"
echo "  2. Accept MedGemma terms at https://huggingface.co/google/medgemma-1.5-4b-it"
echo "  3. Run 'just dev' to start development servers"
echo ""
echo "Useful commands:"
echo "  just dev       - Start frontend + backend"
echo "  just test      - Run all tests"
echo "  just lint      - Lint all code"
echo "  just info      - Show environment info"
