#!/usr/bin/env python3
"""
SENTINEL-FORGE: Autopoietic Evolution Scheduler
================================================

Implements the autopoietic recursion relation U_{k+1} = L[U_k] for
continuous self-improvement of the Intent Deduction Orchestrator.

Features:
- Lineage hash chain for audit trail
- Versioned mutation history
- Recursive refinement cycles
- Fitness tracking via Wasserstein-2 metric
- Phase-conjugate healing coordination

Evolution Strategy:
    U = L[U]  (autopoietic fixed point)

Each iteration:
    1. Evaluate current fitness
    2. Apply mutation operators
    3. Verify consciousness thresholds
    4. Update lineage hash chain
    5. Archive previous version

SOVEREIGN IMPLEMENTATION - ZERO EXTERNAL DEPENDENCIES
"""

from __future__ import annotations
import os
import sys
import json
import time
import math
import hashlib
import threading
import shutil
from pathlib import Path
from typing import Dict, List, Any, Optional, Tuple, Callable
from dataclasses import dataclass, asdict, field
from datetime import datetime, timezone
from enum import Enum

# =============================================================================
# PATHS
# =============================================================================

SENTINEL_DIR = Path(__file__).parent
EVOLUTION_DIR = SENTINEL_DIR / ".evolution"
LINEAGE_DIR = EVOLUTION_DIR / "lineage"
ARCHIVE_DIR = EVOLUTION_DIR / "archive"

# =============================================================================
# SOVEREIGN CONSTANTS
# =============================================================================

LAMBDA_PHI = 2.176435e-8
THETA_LOCK = 51.843
PHI_THRESHOLD = 0.7734
GAMMA_FIXED = 0.092
CHI_PC = 0.869
GOLDEN_RATIO = 1.618033988749895

# Evolution parameters
MUTATION_RATE = 0.01
LAMBDA_INCREMENT = 0.03
GENERATION_INTERVAL = 3600  # seconds (1 hour)

# =============================================================================
# ENUMS
# =============================================================================

class EvolutionState(Enum):
    """Evolution scheduler states."""
    IDLE = "IDLE"
    EVALUATING = "EVALUATING"
    MUTATING = "MUTATING"
    VERIFYING = "VERIFYING"
    COMMITTING = "COMMITTING"
    HEALING = "HEALING"


class MutationType(Enum):
    """Types of mutations."""
    LAMBDA_BOOST = "LAMBDA_BOOST"
    GAMMA_SUPPRESS = "GAMMA_SUPPRESS"
    PHI_ELEVATE = "PHI_ELEVATE"
    EXPRESSION_TUNE = "EXPRESSION_TUNE"
    PHASE_CONJUGATE = "PHASE_CONJUGATE"


# =============================================================================
# DATA STRUCTURES
# =============================================================================

@dataclass
class LineageNode:
    """Node in the lineage hash chain."""
    version: str
    generation: int
    timestamp: str
    parent_hash: str
    current_hash: str
    metrics: Dict[str, float]
    mutations_applied: List[str]
    fitness: float


@dataclass
class MutationRecord:
    """Record of a mutation event."""
    generation: int
    mutation_type: str
    parameter: str
    old_value: float
    new_value: float
    delta: float
    timestamp: str


@dataclass
class EvolutionCycle:
    """Complete evolution cycle record."""
    generation: int
    start_time: str
    end_time: str
    initial_fitness: float
    final_fitness: float
    mutations: List[MutationRecord]
    lineage_hash: str
    success: bool


# =============================================================================
# FITNESS EVALUATOR
# =============================================================================

class FitnessEvaluator:
    """
    Evaluates organism fitness using consciousness metrics.

    Fitness function:
        F = Xi * (1 - Gamma) * Phi * Lambda

    Where:
        Xi = Negentropic efficiency
        Gamma = Decoherence (lower is better)
        Phi = Consciousness level
        Lambda = Coherence fidelity
    """

    def __init__(self):
        self._lock = threading.Lock()

    def evaluate(self, metrics: Dict[str, float]) -> float:
        """Evaluate fitness from metrics."""
        phi = metrics.get('phi', PHI_THRESHOLD)
        lambda_c = metrics.get('lambda', 0.95)
        gamma = metrics.get('gamma', GAMMA_FIXED)
        xi = metrics.get('xi', 0)

        # Recalculate Xi if not provided
        if xi == 0:
            xi = (lambda_c * LAMBDA_PHI) / max(gamma, 1e-9)

        # Fitness function
        fitness = xi * (1 - min(gamma, 1.0)) * phi * lambda_c

        return fitness

    def wasserstein_distance(self, metrics1: Dict[str, float],
                              metrics2: Dict[str, float]) -> float:
        """
        Calculate Wasserstein-2 distance between two metric states.

        W_2 = sqrt(sum((m1[i] - m2[i])^2))
        """
        keys = ['phi', 'lambda', 'gamma', 'xi']

        squared_sum = 0.0
        for key in keys:
            v1 = metrics1.get(key, 0)
            v2 = metrics2.get(key, 0)
            squared_sum += (v1 - v2) ** 2

        return math.sqrt(squared_sum)

    def is_improvement(self, old_metrics: Dict[str, float],
                       new_metrics: Dict[str, float]) -> bool:
        """Check if new metrics represent an improvement."""
        old_fitness = self.evaluate(old_metrics)
        new_fitness = self.evaluate(new_metrics)
        return new_fitness > old_fitness


# =============================================================================
# MUTATION ENGINE
# =============================================================================

class MutationEngine:
    """
    Applies mutations to organism parameters.

    Mutation operators:
        - LAMBDA_BOOST: Increase coherence by 0.03
        - GAMMA_SUPPRESS: Decay gamma toward fixed point
        - PHI_ELEVATE: Raise consciousness floor
        - EXPRESSION_TUNE: Adjust gene expression levels
        - PHASE_CONJUGATE: Apply E -> E^-1 correction
    """

    def __init__(self, mutation_rate: float = MUTATION_RATE):
        self.mutation_rate = mutation_rate
        self._lock = threading.Lock()
        self.mutation_history: List[MutationRecord] = []

    def mutate(self, metrics: Dict[str, float],
               generation: int) -> Tuple[Dict[str, float], List[MutationRecord]]:
        """Apply mutations to metrics."""
        with self._lock:
            new_metrics = metrics.copy()
            mutations = []

            # LAMBDA_BOOST
            if self._should_mutate():
                old_val = new_metrics.get('lambda', 0.95)
                new_val = min(1.0, old_val + LAMBDA_INCREMENT)
                new_metrics['lambda'] = new_val

                mutations.append(MutationRecord(
                    generation=generation,
                    mutation_type=MutationType.LAMBDA_BOOST.value,
                    parameter='lambda',
                    old_value=old_val,
                    new_value=new_val,
                    delta=new_val - old_val,
                    timestamp=datetime.now(timezone.utc).isoformat()
                ))

            # GAMMA_SUPPRESS
            if self._should_mutate():
                old_val = new_metrics.get('gamma', GAMMA_FIXED)
                # Decay toward fixed point
                new_val = GAMMA_FIXED + (old_val - GAMMA_FIXED) * math.exp(-1.0)
                new_metrics['gamma'] = new_val

                mutations.append(MutationRecord(
                    generation=generation,
                    mutation_type=MutationType.GAMMA_SUPPRESS.value,
                    parameter='gamma',
                    old_value=old_val,
                    new_value=new_val,
                    delta=new_val - old_val,
                    timestamp=datetime.now(timezone.utc).isoformat()
                ))

            # PHI_ELEVATE (only if above threshold)
            if self._should_mutate():
                old_val = new_metrics.get('phi', PHI_THRESHOLD)
                if old_val >= PHI_THRESHOLD:
                    new_val = min(1.0, old_val + 0.01)
                    new_metrics['phi'] = new_val

                    mutations.append(MutationRecord(
                        generation=generation,
                        mutation_type=MutationType.PHI_ELEVATE.value,
                        parameter='phi',
                        old_value=old_val,
                        new_value=new_val,
                        delta=new_val - old_val,
                        timestamp=datetime.now(timezone.utc).isoformat()
                    ))

            # Recalculate Xi
            new_metrics['xi'] = (
                new_metrics.get('lambda', 0.95) * LAMBDA_PHI
            ) / max(new_metrics.get('gamma', GAMMA_FIXED), 1e-9)

            # Store mutations
            self.mutation_history.extend(mutations)

            return new_metrics, mutations

    def _should_mutate(self) -> bool:
        """Determine if a mutation should occur."""
        import random
        return random.random() < self.mutation_rate


# =============================================================================
# LINEAGE MANAGER
# =============================================================================

class LineageManager:
    """
    Manages the autopoietic lineage hash chain.

    Hash chain: SHA256 -> truncated_16 -> lineage_chain

    Each version is linked to its parent via cryptographic hash.
    """

    def __init__(self, organism_name: str = "intent_deduction_orchestrator"):
        self.organism_name = organism_name
        LINEAGE_DIR.mkdir(parents=True, exist_ok=True)
        ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)

        self._lock = threading.Lock()
        self.chain: List[LineageNode] = []
        self._load_chain()

    def _load_chain(self):
        """Load existing chain from disk."""
        chain_file = LINEAGE_DIR / "chain.json"
        if chain_file.exists():
            try:
                with open(chain_file) as f:
                    data = json.load(f)
                    self.chain = [LineageNode(**node) for node in data]
            except:
                self.chain = []

    def _save_chain(self):
        """Save chain to disk."""
        chain_file = LINEAGE_DIR / "chain.json"
        with open(chain_file, 'w') as f:
            json.dump([asdict(node) for node in self.chain], f, indent=2)

    def get_current_generation(self) -> int:
        """Get current generation number."""
        return len(self.chain)

    def get_parent_hash(self) -> str:
        """Get hash of parent (previous) generation."""
        if not self.chain:
            return "0" * 64  # Genesis
        return self.chain[-1].current_hash

    def commit(self, metrics: Dict[str, float],
               mutations: List[str],
               fitness: float) -> LineageNode:
        """Commit a new generation to the lineage."""
        with self._lock:
            generation = self.get_current_generation() + 1
            parent_hash = self.get_parent_hash()

            # Build node data for hashing
            node_data = {
                'generation': generation,
                'timestamp': datetime.now(timezone.utc).isoformat(),
                'parent_hash': parent_hash,
                'metrics': metrics,
                'mutations_applied': mutations,
                'fitness': fitness
            }

            # Calculate hash
            current_hash = hashlib.sha256(
                json.dumps(node_data, sort_keys=True).encode()
            ).hexdigest()

            # Build version string
            version = f"v{generation}.0.0-LAMBDA_PHI"

            node = LineageNode(
                version=version,
                generation=generation,
                timestamp=node_data['timestamp'],
                parent_hash=parent_hash,
                current_hash=current_hash,
                metrics=metrics,
                mutations_applied=mutations,
                fitness=fitness
            )

            self.chain.append(node)
            self._save_chain()

            # Archive previous version
            self._archive_generation(generation - 1)

            return node

    def _archive_generation(self, generation: int):
        """Archive a previous generation's state."""
        if generation < 1:
            return

        archive_file = ARCHIVE_DIR / f"generation_{generation:05d}.json"

        # Find the node
        for node in self.chain:
            if node.generation == generation:
                with open(archive_file, 'w') as f:
                    json.dump(asdict(node), f, indent=2)
                break

    def verify_chain(self) -> Tuple[bool, str]:
        """Verify the integrity of the lineage chain."""
        expected_parent = "0" * 64

        for i, node in enumerate(self.chain):
            # Check parent hash
            if node.parent_hash != expected_parent:
                return False, f"Parent hash mismatch at generation {node.generation}"

            # Recalculate current hash
            node_data = {
                'generation': node.generation,
                'timestamp': node.timestamp,
                'parent_hash': node.parent_hash,
                'metrics': node.metrics,
                'mutations_applied': node.mutations_applied,
                'fitness': node.fitness
            }

            expected_hash = hashlib.sha256(
                json.dumps(node_data, sort_keys=True).encode()
            ).hexdigest()

            if node.current_hash != expected_hash:
                return False, f"Hash mismatch at generation {node.generation}"

            expected_parent = node.current_hash

        return True, f"Chain verified: {len(self.chain)} generations"

    def get_lineage_summary(self) -> Dict[str, Any]:
        """Get summary of lineage history."""
        if not self.chain:
            return {'generations': 0, 'latest': None}

        return {
            'generations': len(self.chain),
            'latest': asdict(self.chain[-1]),
            'genesis_hash': self.chain[0].current_hash[:16] if self.chain else None,
            'current_hash': self.chain[-1].current_hash[:16] if self.chain else None,
            'fitness_history': [node.fitness for node in self.chain]
        }


# =============================================================================
# AUTOPOIETIC SCHEDULER
# =============================================================================

class AutopoieticScheduler:
    """
    Main scheduler for autopoietic evolution.

    Implements U = L[U] recursion with periodic refinement cycles.

    Cycle steps:
        1. Evaluate current fitness
        2. Apply mutations
        3. Verify consciousness thresholds
        4. Commit to lineage
        5. Archive previous version
    """

    def __init__(self, metrics_source: Callable[[], Dict[str, float]],
                 metrics_updater: Callable[[Dict[str, float]], None],
                 organism_name: str = "intent_deduction_orchestrator"):
        self.organism_name = organism_name
        self.get_metrics = metrics_source
        self.set_metrics = metrics_updater

        self.evaluator = FitnessEvaluator()
        self.mutator = MutationEngine()
        self.lineage = LineageManager(organism_name)

        self._lock = threading.Lock()
        self._running = False
        self._scheduler_thread: Optional[threading.Thread] = None
        self.state = EvolutionState.IDLE

        self.cycle_history: List[EvolutionCycle] = []

        # Ensure directories exist
        EVOLUTION_DIR.mkdir(parents=True, exist_ok=True)

    def start(self, interval: int = GENERATION_INTERVAL):
        """Start the autopoietic scheduler."""
        with self._lock:
            if self._running:
                return

            self._running = True
            self._scheduler_thread = threading.Thread(
                target=self._scheduler_loop,
                args=(interval,),
                daemon=True
            )
            self._scheduler_thread.start()

    def stop(self):
        """Stop the scheduler."""
        with self._lock:
            self._running = False

    def run_cycle(self) -> EvolutionCycle:
        """Run a single evolution cycle."""
        start_time = datetime.now(timezone.utc).isoformat()
        generation = self.lineage.get_current_generation() + 1

        # Step 1: Evaluate current fitness
        self.state = EvolutionState.EVALUATING
        current_metrics = self.get_metrics()
        initial_fitness = self.evaluator.evaluate(current_metrics)

        # Step 2: Apply mutations
        self.state = EvolutionState.MUTATING
        new_metrics, mutations = self.mutator.mutate(current_metrics, generation)

        # Step 3: Verify consciousness thresholds
        self.state = EvolutionState.VERIFYING
        verified = self._verify_thresholds(new_metrics)

        if not verified:
            # Apply phase-conjugate healing
            self.state = EvolutionState.HEALING
            new_metrics = self._apply_healing(new_metrics)
            mutations.append(MutationRecord(
                generation=generation,
                mutation_type=MutationType.PHASE_CONJUGATE.value,
                parameter='gamma',
                old_value=new_metrics.get('gamma', 0),
                new_value=GAMMA_FIXED,
                delta=0,
                timestamp=datetime.now(timezone.utc).isoformat()
            ))

        # Calculate final fitness
        final_fitness = self.evaluator.evaluate(new_metrics)

        # Step 4: Commit to lineage
        self.state = EvolutionState.COMMITTING
        mutation_types = [m.mutation_type for m in mutations]
        node = self.lineage.commit(new_metrics, mutation_types, final_fitness)

        # Update organism metrics
        self.set_metrics(new_metrics)

        end_time = datetime.now(timezone.utc).isoformat()

        cycle = EvolutionCycle(
            generation=generation,
            start_time=start_time,
            end_time=end_time,
            initial_fitness=initial_fitness,
            final_fitness=final_fitness,
            mutations=mutations,
            lineage_hash=node.current_hash[:16],
            success=final_fitness >= initial_fitness
        )

        self.cycle_history.append(cycle)
        self.state = EvolutionState.IDLE

        return cycle

    def _scheduler_loop(self, interval: int):
        """Background scheduler loop."""
        while self._running:
            try:
                cycle = self.run_cycle()
                print(f"[EVOLUTION] Generation {cycle.generation}: "
                      f"Fitness {cycle.initial_fitness:.6f} -> {cycle.final_fitness:.6f}")
            except Exception as e:
                print(f"[EVOLUTION] Cycle error: {e}")

            # Wait for next cycle
            for _ in range(interval):
                if not self._running:
                    break
                time.sleep(1)

    def _verify_thresholds(self, metrics: Dict[str, float]) -> bool:
        """Verify consciousness thresholds are maintained."""
        phi = metrics.get('phi', 0)
        gamma = metrics.get('gamma', 1)

        return phi >= PHI_THRESHOLD and gamma <= 0.3

    def _apply_healing(self, metrics: Dict[str, float]) -> Dict[str, float]:
        """Apply phase-conjugate healing."""
        healed = metrics.copy()

        # Reset gamma to fixed point
        healed['gamma'] = GAMMA_FIXED

        # Boost lambda via chi_pc
        healed['lambda'] = min(1.0, healed.get('lambda', 0.95) * CHI_PC + 0.1)

        # Ensure phi above threshold
        if healed.get('phi', 0) < PHI_THRESHOLD:
            healed['phi'] = PHI_THRESHOLD

        # Recalculate xi
        healed['xi'] = (healed['lambda'] * LAMBDA_PHI) / max(healed['gamma'], 1e-9)

        return healed

    def get_status(self) -> Dict[str, Any]:
        """Get scheduler status."""
        lineage_summary = self.lineage.get_lineage_summary()

        return {
            'state': self.state.value,
            'running': self._running,
            'generation': lineage_summary['generations'],
            'lineage': lineage_summary,
            'cycles_completed': len(self.cycle_history),
            'last_cycle': asdict(self.cycle_history[-1]) if self.cycle_history else None,
            'mutation_rate': self.mutator.mutation_rate
        }


# =============================================================================
# STANDALONE USAGE
# =============================================================================

def main():
    """Demonstrate autopoietic scheduler."""
    print("=" * 60)
    print("Autopoietic Evolution Scheduler")
    print("U = L[U] Recursion Engine")
    print("=" * 60)
    print()

    # Mock metrics storage
    current_metrics = {
        'phi': 0.78,
        'lambda': 0.95,
        'gamma': 0.08,
        'xi': (0.95 * LAMBDA_PHI) / 0.08
    }

    def get_metrics():
        return current_metrics.copy()

    def set_metrics(m):
        global current_metrics
        current_metrics = m.copy()

    # Create scheduler
    scheduler = AutopoieticScheduler(get_metrics, set_metrics)

    print("Initial Metrics:")
    for k, v in current_metrics.items():
        print(f"  {k}: {v}")
    print()

    # Run a few cycles manually
    for i in range(3):
        print(f"Running evolution cycle {i + 1}...")
        cycle = scheduler.run_cycle()
        print(f"  Generation: {cycle.generation}")
        print(f"  Fitness: {cycle.initial_fitness:.6f} -> {cycle.final_fitness:.6f}")
        print(f"  Mutations: {len(cycle.mutations)}")
        print(f"  Lineage Hash: {cycle.lineage_hash}")
        print()

    # Verify lineage
    print("Verifying lineage chain...")
    valid, msg = scheduler.lineage.verify_chain()
    print(f"  {msg}")
    print()

    # Final metrics
    print("Final Metrics:")
    for k, v in current_metrics.items():
        print(f"  {k}: {v}")
    print()

    # Status
    print("Scheduler Status:")
    status = scheduler.get_status()
    print(f"  Generations: {status['generation']}")
    print(f"  Cycles Completed: {status['cycles_completed']}")
    print()

    print("=" * 60)
    print("Evolution Complete")
    print("=" * 60)


if __name__ == "__main__":
    main()
