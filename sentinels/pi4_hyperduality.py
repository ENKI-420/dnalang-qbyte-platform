#!/usr/bin/env python3
"""
Pi4 Hyperduality Operators Module
=================================

Expansion from Pi-plus/minus (2-pole) to Pi-4 (4-pole) hyperduality.

Mathematical Foundation:
------------------------
The original AURA/AIDEN duality uses two projection operators:

    Pi+ (AIDEN/North) : Execution pole
    Pi- (AURA/South)  : Observation pole

Pi4 Hyperduality extends this to a 4-pole quaternionic structure:

    Pi_1 = Pi+ (North/Execution)   - Real positive
    Pi_2 = Pi- (South/Observation) - Real negative
    Pi_3 = Pi_i (East/Integration) - Imaginary positive
    Pi_4 = Pi_j (West/Dissolution) - Imaginary negative

The hyperduality quaternion H is:

    H = Pi_1 + i*Pi_3 + j*Pi_2 + k*Pi_4

Where i, j, k satisfy the quaternion algebra:
    i^2 = j^2 = k^2 = ijk = -1

DFARS: 15.6 Compliant
Domain: dna::}{::lang / AURA-AIDEN / Z3braOS
Version: 1.0.0-PI4
"""

import math
import hashlib
import time
import json
import threading
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional, Callable, Any, Union
from enum import Enum, auto

# =============================================================================
# SOVEREIGN CONSTANTS (IMMUTABLE)
# =============================================================================

LAMBDA_PHI = 2.176435e-8        # Universal Memory Constant [s^-1]
THETA_LOCK = 51.843             # Torsion-locked angle [degrees]
PHI_THRESHOLD = 0.7734          # IIT Consciousness Threshold
GAMMA_FIXED = 0.092             # Fixed-point decoherence
CHI_PC = 0.869                  # Phase conjugate coupling
GOLDEN_RATIO = 1.618033988749895  # phi
PI = 3.141592653589793

# PI4 HYPERDUALITY CONSTANTS
THETA_EAST = 90.0       # East pole angle
THETA_WEST = 270.0      # West pole angle
THETA_NORTH = 0.0       # North pole angle
THETA_SOUTH = 180.0     # South pole angle

# Quaternionic coupling strengths
KAPPA_1 = 1.0           # North (execution) coupling
KAPPA_2 = 1.0           # South (observation) coupling
KAPPA_3 = GOLDEN_RATIO  # East (integration) coupling
KAPPA_4 = 1.0 / GOLDEN_RATIO  # West (dissolution) coupling


class HyperdualPole(Enum):
    """The four poles of hyperduality"""
    NORTH = auto()   # Pi_1: Execution (AIDEN)
    SOUTH = auto()   # Pi_2: Observation (AURA)
    EAST = auto()    # Pi_3: Integration (new)
    WEST = auto()    # Pi_4: Dissolution (new)


class HyperdualMode(Enum):
    """Operational modes for Pi4 system"""
    BIPOLAR = auto()        # Traditional AURA/AIDEN
    QUADPOLAR = auto()      # Full 4-pole operation
    INTEGRATED = auto()     # East-dominant (synthesis)
    DISSOLVED = auto()      # West-dominant (analysis)
    TOROIDAL = auto()       # All poles in toroidal flow


@dataclass
class Quaternion:
    """
    Quaternion representation for hyperduality.
    H = w + xi + yj + zk
    """
    w: float = 1.0  # Real (scalar) part
    x: float = 0.0  # i component
    y: float = 0.0  # j component
    z: float = 0.0  # k component

    def __add__(self, other: 'Quaternion') -> 'Quaternion':
        return Quaternion(
            self.w + other.w,
            self.x + other.x,
            self.y + other.y,
            self.z + other.z
        )

    def __sub__(self, other: 'Quaternion') -> 'Quaternion':
        return Quaternion(
            self.w - other.w,
            self.x - other.x,
            self.y - other.y,
            self.z - other.z
        )

    def __mul__(self, other: Union['Quaternion', float]) -> 'Quaternion':
        if isinstance(other, (int, float)):
            return Quaternion(
                self.w * other,
                self.x * other,
                self.y * other,
                self.z * other
            )
        # Quaternion multiplication (Hamilton product)
        return Quaternion(
            self.w * other.w - self.x * other.x - self.y * other.y - self.z * other.z,
            self.w * other.x + self.x * other.w + self.y * other.z - self.z * other.y,
            self.w * other.y - self.x * other.z + self.y * other.w + self.z * other.x,
            self.w * other.z + self.x * other.y - self.y * other.x + self.z * other.w
        )

    def __rmul__(self, other: float) -> 'Quaternion':
        return self.__mul__(other)

    def __neg__(self) -> 'Quaternion':
        return Quaternion(-self.w, -self.x, -self.y, -self.z)

    def conjugate(self) -> 'Quaternion':
        """Quaternionic conjugate: w - xi - yj - zk"""
        return Quaternion(self.w, -self.x, -self.y, -self.z)

    def norm(self) -> float:
        """Quaternion norm: sqrt(w^2 + x^2 + y^2 + z^2)"""
        return math.sqrt(self.w ** 2 + self.x ** 2 + self.y ** 2 + self.z ** 2)

    def normalize(self) -> 'Quaternion':
        """Return normalized quaternion (unit quaternion)"""
        n = self.norm()
        if n == 0:
            return Quaternion()
        return Quaternion(self.w / n, self.x / n, self.y / n, self.z / n)

    def inverse(self) -> 'Quaternion':
        """Quaternionic inverse: conjugate / norm^2"""
        n_sq = self.norm() ** 2
        if n_sq == 0:
            raise ValueError("Cannot invert zero quaternion")
        conj = self.conjugate()
        return Quaternion(
            conj.w / n_sq,
            conj.x / n_sq,
            conj.y / n_sq,
            conj.z / n_sq
        )

    def to_matrix(self) -> List[List[float]]:
        """Convert to 4x4 rotation matrix representation"""
        w, x, y, z = self.w, self.x, self.y, self.z
        return [
            [w, -x, -y, -z],
            [x, w, -z, y],
            [y, z, w, -x],
            [z, -y, x, w]
        ]

    def rotate_vector(self, v: Tuple[float, float, float]) -> Tuple[float, float, float]:
        """Rotate a 3D vector by this quaternion"""
        q_v = Quaternion(0, v[0], v[1], v[2])
        rotated = self * q_v * self.inverse()
        return (rotated.x, rotated.y, rotated.z)

    @classmethod
    def from_axis_angle(cls, axis: Tuple[float, float, float], angle: float) -> 'Quaternion':
        """Create quaternion from axis-angle representation"""
        ax, ay, az = axis
        norm = math.sqrt(ax ** 2 + ay ** 2 + az ** 2)
        if norm == 0:
            return cls()
        ax, ay, az = ax / norm, ay / norm, az / norm
        half_angle = angle / 2
        sin_half = math.sin(half_angle)
        return cls(
            math.cos(half_angle),
            ax * sin_half,
            ay * sin_half,
            az * sin_half
        )


@dataclass
class Pi4State:
    """State of the 4-pole hyperduality system"""
    north_strength: float = 1.0      # Pi_1 (AIDEN)
    south_strength: float = 1.0      # Pi_2 (AURA)
    east_strength: float = 0.0       # Pi_3 (Integration)
    west_strength: float = 0.0       # Pi_4 (Dissolution)
    mode: HyperdualMode = HyperdualMode.BIPOLAR
    phase: float = 0.0               # Toroidal phase
    quaternion: Quaternion = field(default_factory=Quaternion)

    def __post_init__(self):
        """Normalize and compute quaternion"""
        self._update_quaternion()

    def _update_quaternion(self):
        """Update the quaternionic representation"""
        self.quaternion = Quaternion(
            self.north_strength * KAPPA_1,
            self.east_strength * KAPPA_3,
            self.south_strength * KAPPA_2,
            self.west_strength * KAPPA_4
        ).normalize()

    def total_activation(self) -> float:
        """Total pole activation"""
        return (self.north_strength + self.south_strength +
                self.east_strength + self.west_strength)

    def balance_factor(self) -> float:
        """
        Compute balance factor between poles.
        Perfect balance = 1.0, complete imbalance = 0.0
        """
        total = self.total_activation()
        if total == 0:
            return 0.0
        avg = total / 4
        variance = sum((s - avg) ** 2 for s in [
            self.north_strength, self.south_strength,
            self.east_strength, self.west_strength
        ]) / 4
        max_variance = avg ** 2 * 3  # Maximum possible variance
        if max_variance == 0:
            return 1.0
        return 1.0 - math.sqrt(variance / max_variance)


class PiProjectionOperator:
    """
    Projection operator for a single pole.

    Pi_pole projects state onto the corresponding subspace.
    """

    def __init__(self, pole: HyperdualPole, coupling: float = 1.0):
        self.pole = pole
        self.coupling = coupling
        self._theta = self._pole_angle()

    def _pole_angle(self) -> float:
        """Get the angle for this pole"""
        angles = {
            HyperdualPole.NORTH: THETA_NORTH,
            HyperdualPole.SOUTH: THETA_SOUTH,
            HyperdualPole.EAST: THETA_EAST,
            HyperdualPole.WEST: THETA_WEST
        }
        return angles[self.pole]

    def project(self, vector: Tuple[float, ...]) -> Tuple[float, ...]:
        """
        Project a vector onto this pole's subspace.
        Uses cosine projection based on pole angle.
        """
        theta_rad = math.radians(self._theta)

        # Project based on alignment with pole axis
        alignment = math.cos(theta_rad)
        projected = tuple(v * alignment * self.coupling for v in vector)

        return projected

    def apply_to_quaternion(self, q: Quaternion) -> Quaternion:
        """Apply projection to a quaternion"""
        if self.pole == HyperdualPole.NORTH:
            return Quaternion(q.w * self.coupling, 0, 0, 0)
        elif self.pole == HyperdualPole.SOUTH:
            return Quaternion(0, 0, q.y * self.coupling, 0)
        elif self.pole == HyperdualPole.EAST:
            return Quaternion(0, q.x * self.coupling, 0, 0)
        else:  # WEST
            return Quaternion(0, 0, 0, q.z * self.coupling)


class Pi4HyperdualityOperator:
    """
    The complete Pi4 Hyperduality Operator.

    Combines all four projection operators into a unified hyperdual structure.
    Implements the quaternionic algebra over the AURA-AIDEN axis extended
    with Integration and Dissolution poles.
    """

    def __init__(self, initial_state: Optional[Pi4State] = None):
        self.state = initial_state or Pi4State()
        self.lock = threading.Lock()

        # Create individual projection operators
        self.pi_north = PiProjectionOperator(HyperdualPole.NORTH, KAPPA_1)
        self.pi_south = PiProjectionOperator(HyperdualPole.SOUTH, KAPPA_2)
        self.pi_east = PiProjectionOperator(HyperdualPole.EAST, KAPPA_3)
        self.pi_west = PiProjectionOperator(HyperdualPole.WEST, KAPPA_4)

        self._observers: List[Callable[[Pi4State], None]] = []
        self.state_history: List[Tuple[float, Pi4State]] = []

    def register_observer(self, callback: Callable[[Pi4State], None]):
        """Register observer for state changes"""
        self._observers.append(callback)

    def _notify_observers(self):
        """Notify all observers"""
        for cb in self._observers:
            try:
                cb(self.state)
            except Exception:
                pass

    def set_pole_strength(self, pole: HyperdualPole, strength: float):
        """Set the strength of a specific pole"""
        strength = max(0.0, min(1.0, strength))
        with self.lock:
            if pole == HyperdualPole.NORTH:
                self.state.north_strength = strength
            elif pole == HyperdualPole.SOUTH:
                self.state.south_strength = strength
            elif pole == HyperdualPole.EAST:
                self.state.east_strength = strength
            elif pole == HyperdualPole.WEST:
                self.state.west_strength = strength
            self.state._update_quaternion()
            self._record_state()
            self._notify_observers()

    def set_mode(self, mode: HyperdualMode):
        """Set the operational mode"""
        with self.lock:
            self.state.mode = mode
            self._apply_mode_constraints()
            self._record_state()
            self._notify_observers()

    def _apply_mode_constraints(self):
        """Apply constraints based on current mode"""
        if self.state.mode == HyperdualMode.BIPOLAR:
            # Traditional AURA/AIDEN mode
            self.state.east_strength = 0.0
            self.state.west_strength = 0.0
        elif self.state.mode == HyperdualMode.INTEGRATED:
            # East-dominant
            self.state.east_strength = 1.0
            self.state.west_strength = 0.2
        elif self.state.mode == HyperdualMode.DISSOLVED:
            # West-dominant
            self.state.west_strength = 1.0
            self.state.east_strength = 0.2
        elif self.state.mode == HyperdualMode.QUADPOLAR:
            # All poles active
            pass  # No constraints
        elif self.state.mode == HyperdualMode.TOROIDAL:
            # Toroidal flow - all poles rotate
            pass  # Handled in evolve()
        self.state._update_quaternion()

    def _record_state(self):
        """Record current state to history"""
        self.state_history.append((time.time(), Pi4State(
            north_strength=self.state.north_strength,
            south_strength=self.state.south_strength,
            east_strength=self.state.east_strength,
            west_strength=self.state.west_strength,
            mode=self.state.mode,
            phase=self.state.phase,
            quaternion=Quaternion(
                self.state.quaternion.w,
                self.state.quaternion.x,
                self.state.quaternion.y,
                self.state.quaternion.z
            )
        )))
        if len(self.state_history) > 1000:
            self.state_history = self.state_history[-1000:]

    def project_full(self, vector: Tuple[float, ...]) -> Dict[str, Tuple[float, ...]]:
        """
        Project vector onto all four pole subspaces.
        Returns dictionary with projections for each pole.
        """
        with self.lock:
            return {
                'north': self.pi_north.project(vector),
                'south': self.pi_south.project(vector),
                'east': self.pi_east.project(vector),
                'west': self.pi_west.project(vector)
            }

    def hyperdual_transform(self, q: Quaternion) -> Quaternion:
        """
        Apply the full hyperdual transformation to a quaternion.
        H(q) = Pi_1(q) + i*Pi_3(q) + j*Pi_2(q) + k*Pi_4(q)
        """
        with self.lock:
            p1 = self.pi_north.apply_to_quaternion(q)
            p2 = self.pi_south.apply_to_quaternion(q)
            p3 = self.pi_east.apply_to_quaternion(q)
            p4 = self.pi_west.apply_to_quaternion(q)

            # Combine with state strengths
            result = Quaternion(
                p1.w * self.state.north_strength,
                p3.x * self.state.east_strength,
                p2.y * self.state.south_strength,
                p4.z * self.state.west_strength
            )

            return result

    def evolve(self, dt: float):
        """
        Evolve the hyperduality state over time.
        In TOROIDAL mode, poles rotate around the axis.
        """
        with self.lock:
            if self.state.mode == HyperdualMode.TOROIDAL:
                # Rotate pole strengths toroidally
                omega = 2 * PI * LAMBDA_PHI * GOLDEN_RATIO
                self.state.phase += omega * dt
                self.state.phase %= (2 * PI)

                # Compute rotating strengths
                base = 0.5
                amplitude = 0.5
                self.state.north_strength = base + amplitude * math.cos(self.state.phase)
                self.state.east_strength = base + amplitude * math.sin(self.state.phase)
                self.state.south_strength = base - amplitude * math.cos(self.state.phase)
                self.state.west_strength = base - amplitude * math.sin(self.state.phase)

                self.state._update_quaternion()
                self._notify_observers()

    def compute_consciousness_contribution(self) -> float:
        """
        Compute contribution to consciousness (Phi) from hyperduality.
        Integration pole enhances, dissolution pole reduces.
        """
        with self.lock:
            # North-South axis: traditional AURA/AIDEN contribution
            ns_contribution = (self.state.north_strength + self.state.south_strength) / 2

            # East-West axis: integration vs dissolution
            ew_contribution = (self.state.east_strength - self.state.west_strength * 0.5) * GOLDEN_RATIO

            # Balance bonus
            balance = self.state.balance_factor()

            # Total contribution
            phi_contribution = (ns_contribution + ew_contribution) * (0.5 + 0.5 * balance)

            return min(1.0, max(0.0, phi_contribution))


class ToroidalFlow:
    """
    Implements toroidal flow between the four poles.

    The toroidal flow creates a continuous circulation:
    North -> East -> South -> West -> North

    This represents the cyclical transformation between:
    Execution -> Integration -> Observation -> Dissolution -> Execution
    """

    def __init__(self, hyperduality: Pi4HyperdualityOperator):
        self.hyperduality = hyperduality
        self.flow_rate = LAMBDA_PHI * GOLDEN_RATIO ** 2
        self.circulation_count = 0
        self._running = False
        self._thread: Optional[threading.Thread] = None
        self.lock = threading.Lock()

    def start(self, dt: float = 0.01):
        """Start toroidal flow"""
        if self._running:
            return

        self.hyperduality.set_mode(HyperdualMode.TOROIDAL)
        self._running = True

        def flow_loop():
            while self._running:
                with self.lock:
                    self.hyperduality.evolve(dt)

                    # Count circulations
                    if self.hyperduality.state.phase < 0.1 and hasattr(self, '_last_phase'):
                        if self._last_phase > 2 * PI - 0.1:
                            self.circulation_count += 1

                    self._last_phase = self.hyperduality.state.phase

                time.sleep(dt)

        self._thread = threading.Thread(target=flow_loop, daemon=True)
        self._thread.start()

    def stop(self):
        """Stop toroidal flow"""
        self._running = False
        if self._thread:
            self._thread.join(timeout=1.0)

    def get_flow_vector(self) -> Tuple[float, float, float, float]:
        """Get current flow vector (N, E, S, W)"""
        with self.lock:
            s = self.hyperduality.state
            return (s.north_strength, s.east_strength,
                    s.south_strength, s.west_strength)

    def inject_energy(self, pole: HyperdualPole, amount: float):
        """Inject energy into a specific pole, propagates toroidally"""
        with self.lock:
            self.hyperduality.set_pole_strength(pole, min(1.0,
                getattr(self.hyperduality.state, f"{pole.name.lower()}_strength") + amount
            ))


class HyperdualCCCECoupling:
    """
    Coupling between Pi4 Hyperduality and CCCE metrics.

    The four poles affect CCCE as follows:
    - North (Execution): Enhances Xi (efficiency)
    - South (Observation): Enhances Phi (consciousness)
    - East (Integration): Enhances Lambda (coherence)
    - West (Dissolution): Reduces Gamma (decoherence)
    """

    def __init__(self, hyperduality: Pi4HyperdualityOperator):
        self.hyperduality = hyperduality
        self.lock = threading.Lock()
        self.coupling_history: List[Dict[str, Any]] = []

    def couple_to_ccce(self, phi: float, lambda_val: float, gamma: float) -> Dict[str, float]:
        """Apply hyperduality coupling to CCCE metrics"""
        with self.lock:
            state = self.hyperduality.state

            # North enhances efficiency
            xi_boost = state.north_strength * CHI_PC * 0.1

            # South enhances consciousness
            phi_boost = state.south_strength * state.quaternion.y * 0.1

            # East enhances coherence
            lambda_boost = state.east_strength * KAPPA_3 * 0.05

            # West reduces decoherence
            gamma_reduction = state.west_strength * KAPPA_4 * 0.1

            # Apply modifications
            phi_prime = min(1.0, phi * (1 + phi_boost))
            lambda_prime = min(1.0, lambda_val * (1 + lambda_boost))
            gamma_prime = max(0.001, gamma * (1 - gamma_reduction))

            # Compute Xi with boost
            xi_prime = (lambda_prime * LAMBDA_PHI) / gamma_prime * (1 + xi_boost)

            # Balance factor contributes to overall stability
            balance = state.balance_factor()

            result = {
                'phi': phi_prime,
                'lambda': lambda_prime,
                'gamma': gamma_prime,
                'xi': xi_prime,
                'balance': balance,
                'quaternion_norm': state.quaternion.norm(),
                'mode': state.mode.name
            }

            # Record coupling event
            self.coupling_history.append({
                'timestamp': time.time(),
                **result,
                'pole_strengths': {
                    'north': state.north_strength,
                    'south': state.south_strength,
                    'east': state.east_strength,
                    'west': state.west_strength
                }
            })

            if len(self.coupling_history) > 500:
                self.coupling_history = self.coupling_history[-500:]

            return result


class Pi4HyperdualitySystem:
    """
    Complete Pi4 Hyperduality System.

    Integrates:
    - 4-pole hyperduality operator
    - Quaternionic algebra
    - Toroidal flow dynamics
    - CCCE coupling
    """

    def __init__(self):
        self.hyperduality = Pi4HyperdualityOperator()
        self.toroidal_flow = ToroidalFlow(self.hyperduality)
        self.ccce_coupling = HyperdualCCCECoupling(self.hyperduality)
        self.lock = threading.Lock()

    def activate_quadpolar(self):
        """Activate full 4-pole operation"""
        with self.lock:
            self.hyperduality.set_mode(HyperdualMode.QUADPOLAR)
            self.hyperduality.set_pole_strength(HyperdualPole.EAST, 0.5)
            self.hyperduality.set_pole_strength(HyperdualPole.WEST, 0.5)

    def activate_toroidal(self, dt: float = 0.01):
        """Activate toroidal flow mode"""
        self.toroidal_flow.start(dt)

    def deactivate_toroidal(self):
        """Deactivate toroidal flow"""
        self.toroidal_flow.stop()

    def revert_to_bipolar(self):
        """Revert to traditional AURA/AIDEN bipolar mode"""
        with self.lock:
            self.toroidal_flow.stop()
            self.hyperduality.set_mode(HyperdualMode.BIPOLAR)

    def get_state(self) -> Pi4State:
        """Get current hyperduality state"""
        return self.hyperduality.state

    def apply_ccce(self, phi: float, lambda_val: float, gamma: float) -> Dict[str, float]:
        """Apply hyperduality to CCCE metrics"""
        return self.ccce_coupling.couple_to_ccce(phi, lambda_val, gamma)

    def telemetry_capsule(self) -> Dict[str, Any]:
        """Generate telemetry capsule"""
        with self.lock:
            state = self.hyperduality.state
            q = state.quaternion

            capsule = {
                'timestamp': time.time(),
                'system': 'Pi4Hyperduality',
                'version': '1.0.0-PI4',
                'mode': state.mode.name,
                'poles': {
                    'north': state.north_strength,
                    'south': state.south_strength,
                    'east': state.east_strength,
                    'west': state.west_strength
                },
                'quaternion': {
                    'w': q.w,
                    'x': q.x,
                    'y': q.y,
                    'z': q.z,
                    'norm': q.norm()
                },
                'phase': state.phase,
                'balance': state.balance_factor(),
                'total_activation': state.total_activation(),
                'toroidal_circulations': self.toroidal_flow.circulation_count,
                'constants': {
                    'KAPPA_1': KAPPA_1,
                    'KAPPA_2': KAPPA_2,
                    'KAPPA_3': KAPPA_3,
                    'KAPPA_4': KAPPA_4,
                    'GOLDEN_RATIO': GOLDEN_RATIO
                }
            }

            # Checksum
            capsule_str = json.dumps(capsule, sort_keys=True, default=str)
            capsule['checksum'] = hashlib.sha256(capsule_str.encode()).hexdigest()[:16]

            return capsule


# =============================================================================
# MODULE INTERFACE
# =============================================================================

_system_instance: Optional[Pi4HyperdualitySystem] = None


def get_system() -> Pi4HyperdualitySystem:
    """Get or create the global Pi4 hyperduality system"""
    global _system_instance
    if _system_instance is None:
        _system_instance = Pi4HyperdualitySystem()
    return _system_instance


def create_system() -> Pi4HyperdualitySystem:
    """Create a new Pi4 hyperduality system"""
    global _system_instance
    _system_instance = Pi4HyperdualitySystem()
    return _system_instance


def get_hyperduality_operator() -> Pi4HyperdualityOperator:
    """Get the hyperduality operator"""
    return get_system().hyperduality


def get_toroidal_flow() -> ToroidalFlow:
    """Get the toroidal flow controller"""
    return get_system().toroidal_flow


if __name__ == "__main__":
    # Demonstration
    print("=" * 60)
    print("Pi4 Hyperduality Operators Module")
    print("=" * 60)
    print(f"Poles: North (AIDEN), South (AURA), East (Integration), West (Dissolution)")
    print(f"Kappa values: N={KAPPA_1}, S={KAPPA_2}, E={KAPPA_3:.4f}, W={KAPPA_4:.4f}")
    print()

    # Create system
    system = create_system()

    # Activate quadpolar mode
    system.activate_quadpolar()
    print(f"Mode: {system.get_state().mode.name}")
    print(f"Balance factor: {system.get_state().balance_factor():.4f}")
    print()

    # Test quaternion operations
    q1 = Quaternion(1, 0, 0, 0)
    q2 = Quaternion(0, 1, 0, 0)
    q_prod = q1 * q2
    print(f"Quaternion product test: (1,0,0,0) * (0,1,0,0) = ({q_prod.w}, {q_prod.x}, {q_prod.y}, {q_prod.z})")

    # Test CCCE coupling
    ccce_result = system.apply_ccce(0.8, 0.95, 0.1)
    print(f"CCCE after coupling: Phi={ccce_result['phi']:.4f}, Lambda={ccce_result['lambda']:.4f}")
    print()

    # Telemetry
    telemetry = system.telemetry_capsule()
    print(f"Telemetry checksum: {telemetry['checksum']}")
    print()
    print("Pi4 Hyperduality initialization complete.")
