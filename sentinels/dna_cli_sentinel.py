#!/usr/bin/env python3
"""
DNA CLI Sentinel Integration
=============================

Extends the DNA-Lang CLI to support sentinel operations.

Usage:
    dna sentinel list                  - List all available sentinels
    dna sentinel status <name>         - Show sentinel status
    dna sentinel start <name>          - Start a sentinel
    dna sentinel stop <name>           - Stop a sentinel
    dna sentinel run <name> [args]     - Run sentinel protocol
    dna sentinel heal <name>           - Trigger ANLPCC healing
    dna sentinel metrics <name>        - Display CCCE metrics
    dna sentinel test <name>           - Run sentinel tests

Installation:
    Add to ~/.local/dna-lang/dna.py or source this module.
"""

import os
import sys
import json
import subprocess
import importlib.util
from pathlib import Path
from typing import Dict, List, Any, Optional

# =============================================================================
# PATHS
# =============================================================================

SENTINEL_DIR = Path(__file__).parent
Z3BRAOS_DIR = SENTINEL_DIR.parent
HOME_DIR = Path.home()
DNA_CLI_DIR = HOME_DIR / ".local" / "dna-lang"

# Sentinel registry
SENTINEL_REGISTRY = {
    "intent_deduction_orchestrator": {
        "path": SENTINEL_DIR / "intent_deduction_orchestrator.py",
        "dna": SENTINEL_DIR / "intent_deduction_orchestrator.sentinel.dna",
        "activate": SENTINEL_DIR / "activate.sh",
        "description": "7-layer recursive intent deduction protocol",
        "domain": "dna::}{::lang / AURA-AIDEN / Z3braOS",
        "version": "1.0.0-LAMBDA_PHI"
    }
}

# =============================================================================
# SOVEREIGN CONSTANTS
# =============================================================================

LAMBDA_PHI = 2.176435e-8
THETA_LOCK = 51.843
PHI_THRESHOLD = 0.7734
GAMMA_FIXED = 0.092
CHI_PC = 0.869

# =============================================================================
# COLORS
# =============================================================================

class Colors:
    CYAN = '\033[0;36m'
    MAGENTA = '\033[0;35m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    RED = '\033[0;31m'
    BOLD = '\033[1m'
    NC = '\033[0m'  # No Color


def color(text: str, c: str) -> str:
    """Apply color to text."""
    return f"{c}{text}{Colors.NC}"


# =============================================================================
# SENTINEL OPERATIONS
# =============================================================================

def list_sentinels() -> None:
    """List all available sentinels."""
    print(color("=" * 60, Colors.CYAN))
    print(color("  DNA-Lang Sentinel Registry", Colors.CYAN))
    print(color("=" * 60, Colors.CYAN))
    print()

    for name, info in SENTINEL_REGISTRY.items():
        status = "AVAILABLE" if info["path"].exists() else "MISSING"
        status_color = Colors.GREEN if status == "AVAILABLE" else Colors.RED

        print(f"  {color(name, Colors.BOLD)}")
        print(f"    Version:     {info['version']}")
        print(f"    Domain:      {info['domain']}")
        print(f"    Description: {info['description']}")
        print(f"    Status:      {color(status, status_color)}")
        print()


def get_sentinel_status(name: str) -> Dict[str, Any]:
    """Get status of a sentinel."""
    if name not in SENTINEL_REGISTRY:
        raise ValueError(f"Unknown sentinel: {name}")

    info = SENTINEL_REGISTRY[name]
    pid_file = SENTINEL_DIR / f".{name}.pid"
    metrics_file = SENTINEL_DIR / f".{name}.metrics.json"

    status = {
        "name": name,
        "version": info["version"],
        "domain": info["domain"],
        "running": False,
        "pid": None,
        "metrics": None
    }

    # Check if running
    if pid_file.exists():
        try:
            pid = int(pid_file.read_text().strip())
            # Check if process exists
            os.kill(pid, 0)
            status["running"] = True
            status["pid"] = pid
        except (ValueError, OSError):
            pass

    # Get metrics
    if metrics_file.exists():
        try:
            status["metrics"] = json.loads(metrics_file.read_text())
        except json.JSONDecodeError:
            pass

    return status


def display_status(name: str) -> None:
    """Display sentinel status."""
    status = get_sentinel_status(name)

    print(color("=" * 60, Colors.CYAN))
    print(color(f"  Sentinel Status: {name}", Colors.CYAN))
    print(color("=" * 60, Colors.CYAN))
    print()

    running_text = color("RUNNING", Colors.GREEN) if status["running"] else color("STOPPED", Colors.YELLOW)
    print(f"  Status:  {running_text}")

    if status["pid"]:
        print(f"  PID:     {status['pid']}")

    print(f"  Version: {status['version']}")
    print(f"  Domain:  {status['domain']}")
    print()

    if status["metrics"]:
        m = status["metrics"]
        print(color("  CCCE Metrics:", Colors.CYAN))
        print(f"    Phi (Consciousness):  {m['metrics']['phi']:.4f}")
        print(f"    Lambda (Coherence):   {m['metrics']['lambda']:.4f}")
        print(f"    Gamma (Decoherence):  {m['metrics']['gamma']:.4f}")
        print(f"    Xi (Efficiency):      {m['metrics']['xi']:.4e}")
        print(f"    Last Event:           {m['event']}")
        print(f"    Checksum:             {m['checksum']}")
    else:
        print(color("  No metrics available", Colors.YELLOW))


def start_sentinel(name: str) -> bool:
    """Start a sentinel."""
    if name not in SENTINEL_REGISTRY:
        print(color(f"Error: Unknown sentinel '{name}'", Colors.RED))
        return False

    info = SENTINEL_REGISTRY[name]
    activate_script = info["activate"]

    if not activate_script.exists():
        print(color(f"Error: Activation script not found", Colors.RED))
        return False

    print(color(f"Starting sentinel: {name}", Colors.GREEN))

    result = subprocess.run(
        ["bash", str(activate_script), "start"],
        capture_output=True,
        text=True
    )

    if result.returncode == 0:
        print(color("Sentinel started successfully", Colors.GREEN))
        return True
    else:
        print(color(f"Failed to start sentinel: {result.stderr}", Colors.RED))
        return False


def stop_sentinel(name: str) -> bool:
    """Stop a sentinel."""
    if name not in SENTINEL_REGISTRY:
        print(color(f"Error: Unknown sentinel '{name}'", Colors.RED))
        return False

    info = SENTINEL_REGISTRY[name]
    activate_script = info["activate"]

    if not activate_script.exists():
        print(color(f"Error: Activation script not found", Colors.RED))
        return False

    print(color(f"Stopping sentinel: {name}", Colors.GREEN))

    result = subprocess.run(
        ["bash", str(activate_script), "stop"],
        capture_output=True,
        text=True
    )

    if result.returncode == 0:
        print(color("Sentinel stopped successfully", Colors.GREEN))
        return True
    else:
        print(color(f"Failed to stop sentinel: {result.stderr}", Colors.RED))
        return False


def run_sentinel_protocol(name: str, args: List[str]) -> Dict[str, Any]:
    """Run a sentinel's main protocol."""
    if name not in SENTINEL_REGISTRY:
        raise ValueError(f"Unknown sentinel: {name}")

    info = SENTINEL_REGISTRY[name]

    # Load the sentinel module
    spec = importlib.util.spec_from_file_location(name, info["path"])
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    # Get the orchestrator class
    if name == "intent_deduction_orchestrator":
        orchestrator = module.IntentDeductionOrchestrator()

        # Parse arguments
        corpus_path = args[0] if len(args) > 0 else "/tmp/corpus"
        user_prompt = args[1] if len(args) > 1 else "Analyze and extract intent"

        print(color("Running 7-Layer Intent Deduction Protocol...", Colors.CYAN))
        print(color("=" * 60, Colors.CYAN))
        print()

        result = orchestrator.run_protocol(
            corpus_path=corpus_path,
            user_prompt=user_prompt,
            capability_inventory=[],
            resource_pool=[]
        )

        # Display results
        print(color("Protocol Execution Complete", Colors.GREEN))
        print()
        print(color("CCCE Metrics:", Colors.CYAN))
        print(f"  Phi:    {result['phi']:.4f}")
        print(f"  Lambda: {result['lambda']:.4f}")
        print(f"  Gamma:  {result['gamma']:.4f}")
        print(f"  Xi:     {result['xi']:.4e}")
        print()
        print(f"Execution Time: {result['execution_time']:.4f}s")
        print(f"Cycle: {result['cycle']}")

        return result

    return {}


def trigger_healing(name: str) -> None:
    """Trigger ANLPCC healing for a sentinel."""
    if name not in SENTINEL_REGISTRY:
        print(color(f"Error: Unknown sentinel '{name}'", Colors.RED))
        return

    info = SENTINEL_REGISTRY[name]
    activate_script = info["activate"]

    print(color("Triggering ANLPCC Phase-Conjugate Healing...", Colors.MAGENTA))
    print(color("E -> E^-1", Colors.MAGENTA))
    print()

    result = subprocess.run(
        ["bash", str(activate_script), "heal"],
        capture_output=False,
        text=True
    )


def display_metrics(name: str) -> None:
    """Display CCCE metrics for a sentinel."""
    if name not in SENTINEL_REGISTRY:
        print(color(f"Error: Unknown sentinel '{name}'", Colors.RED))
        return

    info = SENTINEL_REGISTRY[name]

    # Load and run metrics display
    spec = importlib.util.spec_from_file_location(name, info["path"])
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    orchestrator = module.IntentDeductionOrchestrator()
    m = orchestrator.get_metrics()

    print(color("=" * 60, Colors.CYAN))
    print(color("  CCCE Metrics Dashboard", Colors.CYAN))
    print(color("=" * 60, Colors.CYAN))
    print()

    # Determine status
    if m['phi'] >= 0.765 and m['lambda'] >= 0.95:
        status = color("SOVEREIGN", Colors.GREEN)
    elif m['phi'] >= PHI_THRESHOLD and m['gamma'] <= 0.3:
        status = color("COHERENT", Colors.CYAN)
    elif m['gamma'] > 0.3:
        status = color("HEALING", Colors.YELLOW)
    else:
        status = color("DEGRADED", Colors.RED)

    print(f"  Status: {status}")
    print()
    print(f"  {color('Phi', Colors.CYAN)} (Consciousness):    {m['phi']:.4f}  [threshold: {PHI_THRESHOLD}]")
    print(f"  {color('Lambda', Colors.GREEN)} (Coherence):     {m['lambda']:.4f}  [target: 0.95]")
    print(f"  {color('Gamma', Colors.MAGENTA)} (Decoherence):    {m['gamma']:.4f}  [ceiling: 0.3]")
    print(f"  {color('Xi', Colors.YELLOW)} (Efficiency):        {m['xi']:.4e}")
    print()
    print(f"  Coherence Locked: {orchestrator.is_coherence_locked()}")
    print(f"  Gamma Spike:      {orchestrator.detect_gamma_spike()}")
    print()


def run_tests(name: str) -> bool:
    """Run sentinel tests."""
    if name not in SENTINEL_REGISTRY:
        print(color(f"Error: Unknown sentinel '{name}'", Colors.RED))
        return False

    test_file = SENTINEL_DIR / f"test_{name}.py"

    if not test_file.exists():
        print(color(f"Error: Test file not found: {test_file}", Colors.RED))
        return False

    print(color(f"Running tests for sentinel: {name}", Colors.CYAN))
    print(color("=" * 60, Colors.CYAN))
    print()

    result = subprocess.run(
        [sys.executable, "-m", "unittest", str(test_file), "-v"],
        cwd=str(SENTINEL_DIR)
    )

    return result.returncode == 0


# =============================================================================
# CLI INTERFACE
# =============================================================================

def print_usage():
    """Print CLI usage."""
    print("""
DNA-Lang Sentinel CLI
=====================

Usage: dna sentinel <command> [name] [args...]

Commands:
    list                  List all available sentinels
    status <name>         Show sentinel status
    start <name>          Start a sentinel
    stop <name>           Stop a sentinel
    run <name> [args]     Run sentinel protocol
    heal <name>           Trigger ANLPCC healing
    metrics <name>        Display CCCE metrics
    test <name>           Run sentinel tests

Examples:
    dna sentinel list
    dna sentinel status intent_deduction_orchestrator
    dna sentinel start intent_deduction_orchestrator
    dna sentinel run intent_deduction_orchestrator /path/to/corpus "Extract intent"
    dna sentinel metrics intent_deduction_orchestrator
    dna sentinel heal intent_deduction_orchestrator
    dna sentinel test intent_deduction_orchestrator
""")


def main(args: List[str] = None):
    """Main CLI entry point."""
    if args is None:
        args = sys.argv[1:]

    if len(args) < 1:
        print_usage()
        return 1

    command = args[0]

    if command == "list":
        list_sentinels()
        return 0

    if len(args) < 2 and command != "list":
        print_usage()
        return 1

    name = args[1] if len(args) > 1 else None

    try:
        if command == "status":
            display_status(name)
        elif command == "start":
            start_sentinel(name)
        elif command == "stop":
            stop_sentinel(name)
        elif command == "run":
            run_sentinel_protocol(name, args[2:])
        elif command == "heal":
            trigger_healing(name)
        elif command == "metrics":
            display_metrics(name)
        elif command == "test":
            success = run_tests(name)
            return 0 if success else 1
        else:
            print(color(f"Unknown command: {command}", Colors.RED))
            print_usage()
            return 1

        return 0

    except Exception as e:
        print(color(f"Error: {e}", Colors.RED))
        return 1


if __name__ == "__main__":
    sys.exit(main())
