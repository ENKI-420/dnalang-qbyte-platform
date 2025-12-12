#!/usr/bin/env python3
"""
6dCRSM AgentGPT - Main Entry Point

Autonomous agent system with AURA/AIDEN dual-channel architecture.
Implements 6D Cognitive-Relativistic Space-Manifold topology.

Author: Devin Phillip Davis
Domain: agent.dnalang.dev
DFARS: Compliant
"""

import asyncio
import os
import sys
from pathlib import Path

# Add paths
sys.path.insert(0, str(Path(__file__).parent / "backend"))
sys.path.insert(0, str(Path(__file__).parent / "runtime"))
sys.path.insert(0, str(Path(__file__).parent / "sentinels"))

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import structlog

# Local imports
from backend.config import (
    LAMBDA_PHI, THETA_LOCK, PHI_THRESHOLD, GAMMA_FIXED,
    AgentConfig, load_config, SERVER_CONFIG
)
from backend.agent_runtime import CRSM6DAgentEngine, AgentTask
from backend.dna_parser import parse_dna_file, organism_to_dict
from backend.llm_connector import LLMConnectorFactory
from backend.sandbox import SandboxFactory
from runtime.dna_vm import DNAVM, create_vm
from sentinels.aura_sentinel import AURASentinel
from sentinels.aiden_sentinel import AIDENSentinel


# Configure logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer()
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger()


# ═══════════════════════════════════════════════════════════════════════════════
# API MODELS
# ═══════════════════════════════════════════════════════════════════════════════

class GoalRequest(BaseModel):
    goal: str
    max_iterations: int = 100


class TaskRequest(BaseModel):
    description: str
    tool: str = "analyze"


class CCCEResponse(BaseModel):
    Lambda: float
    Gamma: float
    Phi: float
    Xi: float
    sovereign: bool


class StatusResponse(BaseModel):
    status: str
    version: str
    codename: str
    ccce: CCCEResponse
    tau: int


# ═══════════════════════════════════════════════════════════════════════════════
# APPLICATION
# ═══════════════════════════════════════════════════════════════════════════════

app = FastAPI(
    title="6dCRSM AgentGPT",
    description="Autonomous agent with AURA/AIDEN dual-channel architecture",
    version="1.0.0",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=SERVER_CONFIG.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
config = load_config()
engine: Optional[CRSM6DAgentEngine] = None
vm: Optional[DNAVM] = None
aura: Optional[AURASentinel] = None
aiden: Optional[AIDENSentinel] = None


# ═══════════════════════════════════════════════════════════════════════════════
# LIFECYCLE
# ═══════════════════════════════════════════════════════════════════════════════

@app.on_event("startup")
async def startup():
    global engine, vm, aura, aiden

    logger.info(
        "Starting 6dCRSM AgentGPT",
        version="1.0.0",
        codename="AIDEN_AURA_Agent",
    )

    # Initialize sentinels
    aura = AURASentinel()
    aiden = AIDENSentinel()

    # Initialize VM
    vm = create_vm()

    # Load default organism if exists
    organism_path = Path(__file__).parent / "organisms" / "AIDEN_AURA_AGENT.dna"
    if organism_path.exists():
        try:
            with open(organism_path) as f:
                source = f.read()
            await vm.load_organism(source)
            logger.info("Default organism loaded", path=str(organism_path))
        except Exception as e:
            logger.warning("Failed to load default organism", error=str(e))

    # Initialize agent engine
    engine = CRSM6DAgentEngine(config)

    logger.info(
        "6dCRSM AgentGPT ready",
        lambda_phi=LAMBDA_PHI,
        theta_lock=THETA_LOCK,
    )


@app.on_event("shutdown")
async def shutdown():
    global engine, vm

    logger.info("Shutting down 6dCRSM AgentGPT")

    if engine:
        engine.stop()
    if vm:
        vm.stop()


# ═══════════════════════════════════════════════════════════════════════════════
# ENDPOINTS
# ═══════════════════════════════════════════════════════════════════════════════

@app.get("/")
async def root():
    return {
        "name": "6dCRSM AgentGPT",
        "version": "1.0.0",
        "codename": "AIDEN_AURA_Agent",
        "status": "operational",
        "constants": {
            "ΛΦ": LAMBDA_PHI,
            "θ_lock": THETA_LOCK,
            "Φ_thresh": PHI_THRESHOLD,
            "Γ_fixed": GAMMA_FIXED,
        }
    }


@app.get("/status", response_model=StatusResponse)
async def get_status():
    """Get current agent status"""
    if not engine:
        raise HTTPException(status_code=503, detail="Engine not initialized")

    ccce = engine.ccce
    return StatusResponse(
        status="running" if engine._running else "idle",
        version="1.0.0",
        codename="AIDEN_AURA_Agent",
        ccce=CCCEResponse(
            Lambda=ccce.lambda_val,
            Gamma=ccce.gamma_val,
            Phi=ccce.phi_iit,
            Xi=ccce.xi_val,
            sovereign=ccce.xi_val >= 8.0,
        ),
        tau=engine.crsm6d.tau,
    )


@app.get("/ccce", response_model=CCCEResponse)
async def get_ccce():
    """Get current CCCE metrics"""
    if not engine:
        raise HTTPException(status_code=503, detail="Engine not initialized")

    ccce = engine.ccce
    return CCCEResponse(
        Lambda=ccce.lambda_val,
        Gamma=ccce.gamma_val,
        Phi=ccce.phi_iit,
        Xi=ccce.xi_val,
        sovereign=ccce.xi_val >= 8.0,
    )


@app.post("/goal")
async def set_goal(request: GoalRequest):
    """Set agent goal and start execution"""
    if not engine:
        raise HTTPException(status_code=503, detail="Engine not initialized")

    try:
        # Start agent loop in background
        asyncio.create_task(
            engine.run_loop(request.goal, request.max_iterations)
        )

        return {
            "status": "started",
            "goal": request.goal,
            "max_iterations": request.max_iterations,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/task")
async def add_task(request: TaskRequest):
    """Add a task to the queue"""
    if not engine:
        raise HTTPException(status_code=503, detail="Engine not initialized")

    task = AgentTask(
        id=f"task_{engine.crsm6d.tau}",
        description=request.description,
        tool=request.tool,
    )

    engine.add_task(task)

    return {
        "status": "queued",
        "task_id": task.id,
        "description": task.description,
        "tool": task.tool,
    }


@app.post("/stop")
async def stop_agent():
    """Stop the agent"""
    if engine:
        engine.stop()
    if vm:
        vm.stop()

    return {"status": "stopped"}


@app.get("/telemetry")
async def get_telemetry(limit: int = 100):
    """Get recent telemetry entries"""
    if not engine:
        raise HTTPException(status_code=503, detail="Engine not initialized")

    telemetry = engine.telemetry[-limit:]

    return {
        "count": len(telemetry),
        "entries": [
            {
                "tau": t.get("tau"),
                "event": t.get("event"),
                "data": t.get("data"),
                "ccce": t.get("ccce"),
            }
            for t in telemetry
        ]
    }


@app.get("/memory")
async def get_memory(limit: int = 50):
    """Get agent memory entries"""
    if not engine:
        raise HTTPException(status_code=503, detail="Engine not initialized")

    memory = engine.memory[-limit:]

    return {
        "count": len(memory),
        "entries": memory,
    }


@app.get("/aura")
async def get_aura_state():
    """Get AURA sentinel state"""
    if not aura:
        raise HTTPException(status_code=503, detail="AURA not initialized")

    return aura.get_state()


@app.get("/aiden")
async def get_aiden_state():
    """Get AIDEN sentinel state"""
    if not aiden:
        raise HTTPException(status_code=503, detail="AIDEN not initialized")

    return aiden.get_state()


@app.get("/vm")
async def get_vm_state():
    """Get DNA VM state"""
    if not vm:
        raise HTTPException(status_code=503, detail="VM not initialized")

    return {
        "state": vm.state.state.value,
        "tau": vm.state.tau,
        "ccce": {
            "Lambda": vm.state.lambda_val,
            "Gamma": vm.state.gamma_val,
            "Phi": vm.state.phi_iit,
            "Xi": vm.state.xi_val,
        },
        "organism_loaded": vm.organism is not None,
        "organism_name": vm.organism.name if vm.organism else None,
    }


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    """Run the server"""
    print("""
╔═══════════════════════════════════════════════════════════════════════════════╗
║                          6dCRSM AgentGPT v1.0.0                               ║
║                     AIDEN-AURA Dual-Channel Architecture                      ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║  Physical Constants:                                                          ║
║    ΛΦ = 2.176435e-8    θ_lock = 51.843°    Φ_thresh = 0.7734                 ║
╠═══════════════════════════════════════════════════════════════════════════════╣
║  Sentinels:                                                                   ║
║    AURA  │ Observer  │ South Pole │ Curvature shaping                        ║
║    AIDEN │ Optimizer │ North Pole │ Geodesic minimization                    ║
╚═══════════════════════════════════════════════════════════════════════════════╝
    """)

    uvicorn.run(
        "main:app",
        host=SERVER_CONFIG.host,
        port=SERVER_CONFIG.port,
        reload=SERVER_CONFIG.reload,
        workers=1,  # Single worker for stateful application
    )


if __name__ == "__main__":
    main()
