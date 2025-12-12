#!/usr/bin/env bash
# 6dCRSM AgentGPT Deployment Script
# Sovereign deployment - zero external dependencies

set -euo pipefail

# Physical Constants (Immutable)
export LAMBDA_PHI="2.176435e-8"
export THETA_LOCK="51.843"
export PHI_THRESHOLD="0.7734"
export GAMMA_FIXED="0.092"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo "╔═══════════════════════════════════════════════════════════════════════════════╗"
echo "║                      6dCRSM AgentGPT Deployment                               ║"
echo "║                  AIDEN-AURA Dual-Channel Architecture                         ║"
echo "╚═══════════════════════════════════════════════════════════════════════════════╝"
echo ""
echo "Physical Constants:"
echo "  ΛΦ = $LAMBDA_PHI"
echo "  θ_lock = $THETA_LOCK°"
echo "  Φ_thresh = $PHI_THRESHOLD"
echo "  Γ_fixed = $GAMMA_FIXED"
echo ""

# Parse arguments
COMMAND="${1:-help}"
ENVIRONMENT="${2:-development}"

case "$COMMAND" in
    backend)
        echo "Starting backend..."
        cd "$SCRIPT_DIR"

        # Create virtual environment if needed
        if [ ! -d "venv" ]; then
            python3 -m venv venv
            source venv/bin/activate
            pip install -r requirements.txt
        else
            source venv/bin/activate
        fi

        # Run backend
        python main.py
        ;;

    frontend)
        echo "Starting frontend..."
        cd "$SCRIPT_DIR/frontend"

        # Install dependencies if needed
        if [ ! -d "node_modules" ]; then
            npm install
        fi

        # Run frontend
        npm run dev
        ;;

    ide)
        echo "Starting DNA-Lang IDE..."
        cd "$SCRIPT_DIR"

        if [ ! -d "venv" ]; then
            python3 -m venv venv
            source venv/bin/activate
            pip install -r requirements.txt
        else
            source venv/bin/activate
        fi

        python ide/dna_ide.py "${@:2}"
        ;;

    docker)
        echo "Starting with Docker..."
        cd "$SCRIPT_DIR"
        docker-compose up -d

        echo ""
        echo "Services started:"
        echo "  Backend:  http://localhost:8000"
        echo "  Frontend: http://localhost:3001"
        ;;

    docker-build)
        echo "Building Docker images..."
        cd "$SCRIPT_DIR"
        docker-compose build
        ;;

    docker-stop)
        echo "Stopping Docker services..."
        cd "$SCRIPT_DIR"
        docker-compose down
        ;;

    test)
        echo "Running tests..."
        cd "$SCRIPT_DIR"

        if [ ! -d "venv" ]; then
            python3 -m venv venv
            source venv/bin/activate
            pip install -r requirements.txt
        else
            source venv/bin/activate
        fi

        python -m pytest tests/ -v
        ;;

    verify)
        echo "Verifying installation..."
        echo ""

        # Check Python
        if command -v python3 &> /dev/null; then
            echo "✓ Python3: $(python3 --version)"
        else
            echo "✗ Python3 not found"
        fi

        # Check Node
        if command -v node &> /dev/null; then
            echo "✓ Node.js: $(node --version)"
        else
            echo "✗ Node.js not found"
        fi

        # Check Docker
        if command -v docker &> /dev/null; then
            echo "✓ Docker: $(docker --version)"
        else
            echo "✗ Docker not found (optional)"
        fi

        # Check files
        echo ""
        echo "Files:"

        if [ -f "$SCRIPT_DIR/main.py" ]; then
            echo "✓ main.py"
        else
            echo "✗ main.py missing"
        fi

        if [ -f "$SCRIPT_DIR/backend/agent_runtime.py" ]; then
            echo "✓ backend/agent_runtime.py"
        else
            echo "✗ backend/agent_runtime.py missing"
        fi

        if [ -f "$SCRIPT_DIR/organisms/AIDEN_AURA_AGENT.dna" ]; then
            echo "✓ organisms/AIDEN_AURA_AGENT.dna"
        else
            echo "✗ organisms/AIDEN_AURA_AGENT.dna missing"
        fi

        if [ -f "$SCRIPT_DIR/frontend/package.json" ]; then
            echo "✓ frontend/package.json"
        else
            echo "✗ frontend/package.json missing"
        fi
        ;;

    help|*)
        echo "Usage: $0 <command> [environment]"
        echo ""
        echo "Commands:"
        echo "  backend       Start the backend server"
        echo "  frontend      Start the frontend development server"
        echo "  ide [file]    Start the DNA-Lang IDE"
        echo "  docker        Start all services with Docker"
        echo "  docker-build  Build Docker images"
        echo "  docker-stop   Stop Docker services"
        echo "  test          Run tests"
        echo "  verify        Verify installation"
        echo "  help          Show this help"
        echo ""
        echo "Examples:"
        echo "  $0 backend"
        echo "  $0 frontend"
        echo "  $0 ide organisms/AIDEN_AURA_AGENT.dna"
        echo "  $0 docker"
        ;;
esac
