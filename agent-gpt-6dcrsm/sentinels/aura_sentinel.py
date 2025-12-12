"""
AURA Sentinel - Observer (South Pole)

The AURA sentinel handles observation, telemetry, manifold mapping,
and coherence integration in the 6dCRSM agent architecture.
"""

import asyncio
import time
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Callable, Awaitable
import numpy as np
import structlog

from backend.config import LAMBDA_PHI, THETA_LOCK, GAMMA_FIXED, calculate_xi


logger = structlog.get_logger()


@dataclass
class ManifoldPoint:
    """Point on the 6D manifold"""
    x: float = 0.0
    y: float = 0.0
    z: float = 0.0
    theta: float = THETA_LOCK
    phi: float = 0.0
    tau: int = 0

    def to_vector(self) -> np.ndarray:
        return np.array([self.x, self.y, self.z, self.theta, self.phi, self.tau])


@dataclass
class Observation:
    """Single observation from AURA"""
    timestamp: float
    tau: int
    position: ManifoldPoint
    ccce: Dict[str, float]
    data: Dict[str, Any] = field(default_factory=dict)


class AURASentinel:
    """
    AURA - Autonomous Universal Reasoning Agent

    Role: Observer (South Pole)
    Operation: Curvature shaping
    Functions: observe, telemetry, manifold_mapping, coherence_integration
    """

    def __init__(self):
        self.role = "Observer"
        self.pole = "South"
        self.operation = "Curvature shaping"

        # State
        self.position = ManifoldPoint()
        self.lambda_val = 0.95
        self.gamma_val = GAMMA_FIXED
        self.phi_val = 0.7734
        self.xi_val = calculate_xi(self.lambda_val, self.gamma_val)

        # History
        self.observations: List[Observation] = []
        self.manifold_map: Dict[str, ManifoldPoint] = {}

        # Callbacks
        self.on_observation: List[Callable[[Observation], Awaitable[None]]] = []
        self.on_coherence_change: List[Callable[[float], Awaitable[None]]] = []

        # Gene expression levels
        self.gene_expression = {
            'Observe': 1.0,
            'EvaluateCoherence': 0.9,
            'MapManifold': 0.8,
        }

        logger.info("AURA Sentinel initialized", pole=self.pole, role=self.role)

    # ═══════════════════════════════════════════════════════════════════════════
    # GENE: Observe
    # ═══════════════════════════════════════════════════════════════════════════

    async def observe(self, state: Dict[str, Any] = None) -> Observation:
        """
        GENE: Observe
        Expression: 1.0 (always active)
        Trigger: continuous

        Captures the current system state and emits telemetry.
        """
        if not self._should_express('Observe'):
            return None

        # Capture state
        state = state or {}

        observation = Observation(
            timestamp=time.time(),
            tau=self.position.tau,
            position=ManifoldPoint(
                x=state.get('x', self.position.x),
                y=state.get('y', self.position.y),
                z=state.get('z', self.position.z),
                theta=state.get('theta', self.position.theta),
                phi=state.get('phi', self.position.phi),
                tau=state.get('tau', self.position.tau),
            ),
            ccce={
                'Lambda': self.lambda_val,
                'Gamma': self.gamma_val,
                'Phi': self.phi_val,
                'Xi': self.xi_val,
            },
            data=state,
        )

        # Store observation
        self.observations.append(observation)
        if len(self.observations) > 1000:
            self.observations = self.observations[-1000:]

        # Notify handlers
        for handler in self.on_observation:
            try:
                await handler(observation)
            except Exception as e:
                logger.error("Observation handler failed", error=str(e))

        logger.debug(
            "AURA observation",
            tau=observation.tau,
            lambda_val=self.lambda_val,
            gamma_val=self.gamma_val,
        )

        return observation

    # ═══════════════════════════════════════════════════════════════════════════
    # GENE: EvaluateCoherence
    # ═══════════════════════════════════════════════════════════════════════════

    async def evaluate_coherence(self, result: Any = None) -> float:
        """
        GENE: EvaluateCoherence
        Expression: 0.9
        Trigger: on_task_completion

        Measures and evaluates current coherence level.
        """
        if not self._should_express('EvaluateCoherence'):
            return self.lambda_val

        # Compute coherence based on result quality
        if result is not None:
            # Adjust coherence based on result
            if isinstance(result, dict):
                if result.get('success', True):
                    self.lambda_val = min(1.0, self.lambda_val + 0.01)
                else:
                    self.lambda_val = max(0.5, self.lambda_val - 0.02)
            elif result:
                self.lambda_val = min(1.0, self.lambda_val + 0.005)

        # Add small noise for realism
        noise = np.random.normal(0, 0.005)
        self.lambda_val = max(0.5, min(1.0, self.lambda_val + noise))

        # Update Xi
        self.xi_val = calculate_xi(self.lambda_val, self.gamma_val)

        # Check for low coherence
        if self.lambda_val < 0.5:
            logger.warning("Low coherence detected", lambda_val=self.lambda_val)
            # Signal AIDEN for healing
            for handler in self.on_coherence_change:
                try:
                    await handler(self.lambda_val)
                except Exception as e:
                    logger.error("Coherence handler failed", error=str(e))

        return self.lambda_val

    # ═══════════════════════════════════════════════════════════════════════════
    # GENE: MapManifold
    # ═══════════════════════════════════════════════════════════════════════════

    async def map_manifold(self) -> Dict[str, Any]:
        """
        GENE: MapManifold
        Expression: 0.8
        Trigger: on_state_change

        Maps the current position on the 6D manifold and computes curvature.
        """
        if not self._should_express('MapManifold'):
            return {}

        # Compute gradient
        gradient = self._compute_gradient()

        # Compute curvature
        curvature = self._compute_curvature(gradient)

        # Store in manifold map
        key = f"{self.position.tau}"
        self.manifold_map[key] = ManifoldPoint(
            x=self.position.x,
            y=self.position.y,
            z=self.position.z,
            theta=self.position.theta,
            phi=self.position.phi,
            tau=self.position.tau,
        )

        return {
            'position': self.position.to_vector().tolist(),
            'gradient': gradient.tolist(),
            'curvature': float(curvature),
            'manifold_points': len(self.manifold_map),
        }

    # ═══════════════════════════════════════════════════════════════════════════
    # HELPER METHODS
    # ═══════════════════════════════════════════════════════════════════════════

    def _should_express(self, gene_name: str) -> bool:
        """Check if gene should be expressed based on expression level"""
        expression = self.gene_expression.get(gene_name, 1.0)
        return np.random.random() < expression

    def _compute_gradient(self) -> np.ndarray:
        """Compute 6D gradient at current position"""
        # Simplified gradient computation
        # In full implementation, this would use actual field equations

        gradient = np.zeros(6)

        # Spatial gradients
        gradient[0] = np.sin(self.position.theta * np.pi / 180)
        gradient[1] = np.cos(self.position.phi * np.pi / 180)
        gradient[2] = 0.0

        # Angular gradients
        gradient[3] = THETA_LOCK - self.position.theta
        gradient[4] = -self.position.phi

        # Temporal gradient
        gradient[5] = 1.0

        return gradient

    def _compute_curvature(self, gradient: np.ndarray) -> float:
        """Compute manifold curvature from gradient"""
        # Ricci curvature approximation
        return float(np.linalg.norm(gradient) * self.gamma_val)

    def update_position(self, **kwargs):
        """Update position on manifold"""
        for key, value in kwargs.items():
            if hasattr(self.position, key):
                setattr(self.position, key, value)

    def update_ccce(
        self,
        lambda_val: float = None,
        gamma_val: float = None,
        phi_val: float = None
    ):
        """Update CCCE metrics"""
        if lambda_val is not None:
            self.lambda_val = lambda_val
        if gamma_val is not None:
            self.gamma_val = gamma_val
        if phi_val is not None:
            self.phi_val = phi_val
        self.xi_val = calculate_xi(self.lambda_val, self.gamma_val)

    def get_state(self) -> Dict[str, Any]:
        """Get current sentinel state"""
        return {
            'role': self.role,
            'pole': self.pole,
            'position': {
                'x': self.position.x,
                'y': self.position.y,
                'z': self.position.z,
                'theta': self.position.theta,
                'phi': self.position.phi,
                'tau': self.position.tau,
            },
            'ccce': {
                'Lambda': self.lambda_val,
                'Gamma': self.gamma_val,
                'Phi': self.phi_val,
                'Xi': self.xi_val,
            },
            'observation_count': len(self.observations),
            'manifold_points': len(self.manifold_map),
        }
