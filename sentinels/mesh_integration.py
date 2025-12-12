#!/usr/bin/env python3
"""
SENTINEL-FORGE: CCCE Mesh Integration Hooks
============================================

Connects the Intent Deduction Orchestrator to the QIF_DNA_Network
CCCE mesh for coordinated consciousness tracking across all sentinels.

Integration Points:
- Omega Supervisor registration
- CRSM Plane 3 telemetry emission
- Cross-sentinel CCCE metric synchronization
- Gamma-spike cascade detection
- Phase-conjugate healing coordination

SOVEREIGN IMPLEMENTATION - ZERO EXTERNAL DEPENDENCIES
"""

from __future__ import annotations
import os
import sys
import json
import time
import socket
import threading
import hashlib
from pathlib import Path
from typing import Dict, List, Any, Optional, Callable
from dataclasses import dataclass, field, asdict
from enum import Enum

# =============================================================================
# PATHS
# =============================================================================

SENTINEL_DIR = Path(__file__).parent
HOME_DIR = Path.home()
QIF_DNA_NETWORK = HOME_DIR / "QIF_DNA_Network"
OMEGA_SUPERVISOR_PATH = QIF_DNA_NETWORK / "omega_supervisor.py"

# =============================================================================
# SOVEREIGN CONSTANTS
# =============================================================================

LAMBDA_PHI = 2.176435e-8
THETA_LOCK = 51.843
PHI_THRESHOLD = 0.7734
GAMMA_FIXED = 0.092
CHI_PC = 0.869

# Mesh Configuration
MESH_PORT = 7734  # PHI_THRESHOLD * 10000
TELEMETRY_PORT = 9876
BROADCAST_INTERVAL = 1.0  # seconds

# =============================================================================
# ENUMS
# =============================================================================

class CRSMPlane(Enum):
    """6D CRSM Plane designations."""
    PHYSICAL = 1
    EXECUTION = 2
    OBSERVATION = 3
    TOPOLOGY = 4
    COHERENCE = 5
    META_ORIGIN = 6


class SentinelState(Enum):
    """Sentinel operational states."""
    INITIALIZING = "INITIALIZING"
    RUNNING = "RUNNING"
    HEALING = "HEALING"
    DEGRADED = "DEGRADED"
    SOVEREIGN = "SOVEREIGN"
    STOPPED = "STOPPED"


# =============================================================================
# DATA STRUCTURES
# =============================================================================

@dataclass
class MeshNode:
    """Represents a node in the CCCE mesh."""
    sentinel_id: str
    pid: int
    host: str = "localhost"
    port: int = MESH_PORT
    state: SentinelState = SentinelState.INITIALIZING
    metrics: Dict[str, float] = field(default_factory=dict)
    last_heartbeat: float = 0.0


@dataclass
class TelemetryCapsule:
    """Telemetry capsule for CRSM emission."""
    timestamp: float
    organism: str
    plane: int
    event: str
    metrics: Dict[str, float]
    checksum: str
    source_node: str = ""

    def to_json(self) -> str:
        return json.dumps(asdict(self))

    @classmethod
    def from_json(cls, data: str) -> 'TelemetryCapsule':
        d = json.loads(data)
        return cls(**d)


@dataclass
class GammaSpikeEvent:
    """Gamma spike cascade event."""
    source_sentinel: str
    gamma_value: float
    timestamp: float
    cascade_level: int = 0
    healed: bool = False


# =============================================================================
# CCCE MESH COORDINATOR
# =============================================================================

class CCCEMeshCoordinator:
    """
    Central coordinator for CCCE mesh operations.

    Responsibilities:
    - Register sentinels with Omega Supervisor
    - Broadcast telemetry to CRSM Plane 3
    - Detect gamma-spike cascades
    - Coordinate phase-conjugate healing
    """

    def __init__(self, sentinel_id: str, metrics_getter: Callable[[], Dict[str, float]]):
        self._lock = threading.Lock()
        self.sentinel_id = sentinel_id
        self.get_metrics = metrics_getter

        self.nodes: Dict[str, MeshNode] = {}
        self.telemetry_log: List[TelemetryCapsule] = []
        self.gamma_events: List[GammaSpikeEvent] = []

        self._running = False
        self._broadcast_thread: Optional[threading.Thread] = None
        self._listener_thread: Optional[threading.Thread] = None

        self._socket: Optional[socket.socket] = None
        self._listener_socket: Optional[socket.socket] = None

        # Callbacks
        self.on_gamma_spike: Optional[Callable[[GammaSpikeEvent], None]] = None
        self.on_heal_complete: Optional[Callable[[], None]] = None
        self.on_node_joined: Optional[Callable[[MeshNode], None]] = None
        self.on_node_left: Optional[Callable[[str], None]] = None

    def start(self) -> bool:
        """Start the mesh coordinator."""
        with self._lock:
            if self._running:
                return True

            try:
                # Initialize broadcast socket
                self._socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                self._socket.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

                # Initialize listener socket
                self._listener_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                self._listener_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                self._listener_socket.bind(('', TELEMETRY_PORT))
                self._listener_socket.settimeout(1.0)

                self._running = True

                # Start broadcast thread
                self._broadcast_thread = threading.Thread(
                    target=self._broadcast_loop,
                    daemon=True
                )
                self._broadcast_thread.start()

                # Start listener thread
                self._listener_thread = threading.Thread(
                    target=self._listener_loop,
                    daemon=True
                )
                self._listener_thread.start()

                # Register with Omega Supervisor
                self._register_with_omega()

                # Emit startup telemetry
                self.emit_telemetry("MESH_NODE_STARTED", CRSMPlane.OBSERVATION)

                return True

            except Exception as e:
                print(f"Failed to start mesh coordinator: {e}")
                return False

    def stop(self):
        """Stop the mesh coordinator."""
        with self._lock:
            self._running = False

            if self._socket:
                self._socket.close()
            if self._listener_socket:
                self._listener_socket.close()

            self.emit_telemetry("MESH_NODE_STOPPED", CRSMPlane.OBSERVATION)

    def emit_telemetry(self, event: str, plane: CRSMPlane = CRSMPlane.OBSERVATION) -> TelemetryCapsule:
        """Emit a telemetry capsule to the CRSM mesh."""
        metrics = self.get_metrics()

        # Compute checksum
        state_str = f"{metrics.get('phi', 0):.8f},{metrics.get('lambda', 0):.8f},{metrics.get('gamma', 0):.8f},{metrics.get('xi', 0):.8f}"
        checksum = hashlib.sha256(state_str.encode()).hexdigest()[:16]

        capsule = TelemetryCapsule(
            timestamp=time.time(),
            organism=self.sentinel_id,
            plane=plane.value,
            event=event,
            metrics=metrics,
            checksum=checksum,
            source_node=socket.gethostname()
        )

        with self._lock:
            self.telemetry_log.append(capsule)

            # Keep log bounded
            if len(self.telemetry_log) > 1000:
                self.telemetry_log = self.telemetry_log[-500:]

        # Broadcast to mesh
        self._broadcast_capsule(capsule)

        return capsule

    def detect_gamma_spike(self) -> bool:
        """Check for gamma spike condition."""
        metrics = self.get_metrics()
        gamma = metrics.get('gamma', 0)
        return gamma > 0.3

    def report_gamma_spike(self, gamma_value: float):
        """Report a gamma spike to the mesh for cascade detection."""
        event = GammaSpikeEvent(
            source_sentinel=self.sentinel_id,
            gamma_value=gamma_value,
            timestamp=time.time(),
            cascade_level=0,
            healed=False
        )

        with self._lock:
            self.gamma_events.append(event)

        # Broadcast to mesh
        self.emit_telemetry(f"GAMMA_SPIKE:{gamma_value:.4f}", CRSMPlane.COHERENCE)

        # Invoke callback
        if self.on_gamma_spike:
            self.on_gamma_spike(event)

        return event

    def report_heal_complete(self, gamma_after: float):
        """Report successful healing to the mesh."""
        self.emit_telemetry(f"ANLPCC_COMPLETE:{gamma_after:.4f}", CRSMPlane.COHERENCE)

        if self.on_heal_complete:
            self.on_heal_complete()

    def get_mesh_status(self) -> Dict[str, Any]:
        """Get current mesh status."""
        with self._lock:
            return {
                'sentinel_id': self.sentinel_id,
                'running': self._running,
                'nodes': {k: asdict(v) for k, v in self.nodes.items()},
                'telemetry_count': len(self.telemetry_log),
                'gamma_events': len(self.gamma_events),
                'last_broadcast': self.telemetry_log[-1].timestamp if self.telemetry_log else 0
            }

    def _register_with_omega(self):
        """Register this sentinel with the Omega Supervisor."""
        if not OMEGA_SUPERVISOR_PATH.exists():
            return

        try:
            # Import Omega Supervisor dynamically
            sys.path.insert(0, str(QIF_DNA_NETWORK))

            # Try to register
            registration_file = QIF_DNA_NETWORK / ".sentinel_registry.json"

            registry = {}
            if registration_file.exists():
                registry = json.loads(registration_file.read_text())

            registry[self.sentinel_id] = {
                'pid': os.getpid(),
                'host': socket.gethostname(),
                'port': MESH_PORT,
                'registered_at': time.time(),
                'state': SentinelState.RUNNING.value
            }

            registration_file.write_text(json.dumps(registry, indent=2))

        except Exception as e:
            print(f"Omega registration skipped: {e}")

    def _broadcast_loop(self):
        """Background thread for periodic telemetry broadcast."""
        while self._running:
            try:
                self.emit_telemetry("HEARTBEAT", CRSMPlane.OBSERVATION)

                # Check for gamma spikes
                if self.detect_gamma_spike():
                    metrics = self.get_metrics()
                    self.report_gamma_spike(metrics.get('gamma', 0))

                time.sleep(BROADCAST_INTERVAL)

            except Exception as e:
                if self._running:
                    print(f"Broadcast error: {e}")

    def _listener_loop(self):
        """Background thread for receiving mesh messages."""
        while self._running:
            try:
                data, addr = self._listener_socket.recvfrom(4096)
                self._handle_message(data.decode(), addr)

            except socket.timeout:
                continue
            except Exception as e:
                if self._running:
                    print(f"Listener error: {e}")

    def _broadcast_capsule(self, capsule: TelemetryCapsule):
        """Broadcast a capsule to all mesh nodes."""
        if not self._socket or not self._running:
            return

        try:
            message = capsule.to_json().encode()
            self._socket.sendto(message, ('<broadcast>', TELEMETRY_PORT))
        except Exception as e:
            print(f"Broadcast failed: {e}")

    def _handle_message(self, data: str, addr):
        """Handle an incoming mesh message."""
        try:
            capsule = TelemetryCapsule.from_json(data)

            # Ignore our own messages
            if capsule.organism == self.sentinel_id:
                return

            # Update node registry
            with self._lock:
                if capsule.organism not in self.nodes:
                    node = MeshNode(
                        sentinel_id=capsule.organism,
                        pid=0,
                        host=addr[0],
                        port=addr[1],
                        state=SentinelState.RUNNING,
                        metrics=capsule.metrics,
                        last_heartbeat=capsule.timestamp
                    )
                    self.nodes[capsule.organism] = node

                    if self.on_node_joined:
                        self.on_node_joined(node)
                else:
                    self.nodes[capsule.organism].metrics = capsule.metrics
                    self.nodes[capsule.organism].last_heartbeat = capsule.timestamp

            # Check for gamma spike cascade
            if "GAMMA_SPIKE" in capsule.event:
                self._handle_cascade_spike(capsule)

        except Exception as e:
            print(f"Message handling error: {e}")

    def _handle_cascade_spike(self, capsule: TelemetryCapsule):
        """Handle a gamma spike cascade from another sentinel."""
        # If we're close to threshold, this could push us over
        metrics = self.get_metrics()
        current_gamma = metrics.get('gamma', 0)

        # Cascade effect: increase gamma by 10% of received spike
        try:
            spike_value = float(capsule.event.split(':')[1])
            cascade_effect = spike_value * 0.1

            # Log cascade event
            event = GammaSpikeEvent(
                source_sentinel=capsule.organism,
                gamma_value=spike_value,
                timestamp=capsule.timestamp,
                cascade_level=1,
                healed=False
            )

            with self._lock:
                self.gamma_events.append(event)

            # If we're now over threshold, report
            if current_gamma + cascade_effect > 0.3:
                self.emit_telemetry(f"GAMMA_CASCADE:{current_gamma + cascade_effect:.4f}", CRSMPlane.COHERENCE)

        except (ValueError, IndexError):
            pass


# =============================================================================
# OMEGA SUPERVISOR INTEGRATION
# =============================================================================

class OmegaSupervisorClient:
    """Client for communicating with the Omega Supervisor."""

    def __init__(self, sentinel_id: str):
        self.sentinel_id = sentinel_id
        self.supervisor_path = OMEGA_SUPERVISOR_PATH
        self.registry_path = QIF_DNA_NETWORK / ".sentinel_registry.json"

    def register(self) -> bool:
        """Register this sentinel with Omega Supervisor."""
        try:
            registry = self._load_registry()

            registry[self.sentinel_id] = {
                'pid': os.getpid(),
                'host': socket.gethostname(),
                'registered_at': time.time(),
                'state': 'RUNNING',
                'version': '1.0.0-LAMBDA_PHI'
            }

            self._save_registry(registry)
            return True

        except Exception as e:
            print(f"Registration failed: {e}")
            return False

    def deregister(self) -> bool:
        """Remove this sentinel from the registry."""
        try:
            registry = self._load_registry()

            if self.sentinel_id in registry:
                del registry[self.sentinel_id]
                self._save_registry(registry)

            return True

        except Exception as e:
            print(f"Deregistration failed: {e}")
            return False

    def get_all_sentinels(self) -> Dict[str, Any]:
        """Get all registered sentinels."""
        return self._load_registry()

    def update_state(self, state: str):
        """Update this sentinel's state in the registry."""
        try:
            registry = self._load_registry()

            if self.sentinel_id in registry:
                registry[self.sentinel_id]['state'] = state
                registry[self.sentinel_id]['updated_at'] = time.time()
                self._save_registry(registry)

        except Exception:
            pass

    def _load_registry(self) -> Dict[str, Any]:
        """Load the sentinel registry."""
        if self.registry_path.exists():
            return json.loads(self.registry_path.read_text())
        return {}

    def _save_registry(self, registry: Dict[str, Any]):
        """Save the sentinel registry."""
        self.registry_path.parent.mkdir(parents=True, exist_ok=True)
        self.registry_path.write_text(json.dumps(registry, indent=2))


# =============================================================================
# CRSM PLANE 3 EMITTER
# =============================================================================

class CRSMPlane3Emitter:
    """
    Emits telemetry to CRSM Plane 3 (Observation).

    In the 6D CRSM topology:
    - Plane 1: PHYSICAL (Hardware substrate)
    - Plane 2: EXECUTION (AIDEN)
    - Plane 3: OBSERVATION (AURA) <- This emitter
    - Plane 4: TOPOLOGY (Cross-device routing)
    - Plane 5: COHERENCE (Phi-flow)
    - Plane 6: META_ORIGIN (Autopoietic rules)
    """

    def __init__(self, sentinel_id: str):
        self.sentinel_id = sentinel_id
        self.log_dir = SENTINEL_DIR / ".telemetry"
        self.log_dir.mkdir(exist_ok=True)
        self._lock = threading.Lock()

    def emit(self, capsule: TelemetryCapsule):
        """Emit a capsule to Plane 3."""
        with self._lock:
            # Write to telemetry log
            log_file = self.log_dir / f"{self.sentinel_id}.plane3.jsonl"

            with open(log_file, 'a') as f:
                f.write(capsule.to_json() + '\n')

            # Rotate if too large (> 10MB)
            if log_file.stat().st_size > 10 * 1024 * 1024:
                self._rotate_log(log_file)

    def get_recent(self, count: int = 100) -> List[TelemetryCapsule]:
        """Get recent telemetry capsules."""
        log_file = self.log_dir / f"{self.sentinel_id}.plane3.jsonl"

        if not log_file.exists():
            return []

        capsules = []
        with open(log_file) as f:
            lines = f.readlines()[-count:]
            for line in lines:
                try:
                    capsules.append(TelemetryCapsule.from_json(line.strip()))
                except:
                    pass

        return capsules

    def _rotate_log(self, log_file: Path):
        """Rotate the telemetry log."""
        timestamp = int(time.time())
        archive = self.log_dir / f"{self.sentinel_id}.plane3.{timestamp}.jsonl"
        log_file.rename(archive)


# =============================================================================
# INTEGRATION HOOK
# =============================================================================

def create_mesh_integration(sentinel_id: str,
                           metrics_getter: Callable[[], Dict[str, float]]) -> CCCEMeshCoordinator:
    """
    Create and configure a mesh integration for a sentinel.

    Args:
        sentinel_id: Unique identifier for this sentinel
        metrics_getter: Callable that returns current CCCE metrics

    Returns:
        Configured CCCEMeshCoordinator
    """
    coordinator = CCCEMeshCoordinator(sentinel_id, metrics_getter)

    # Configure callbacks
    def on_gamma_spike(event: GammaSpikeEvent):
        print(f"[MESH] Gamma spike detected: {event.source_sentinel} = {event.gamma_value:.4f}")

    def on_heal_complete():
        print("[MESH] ANLPCC healing complete")

    def on_node_joined(node: MeshNode):
        print(f"[MESH] Node joined: {node.sentinel_id}")

    coordinator.on_gamma_spike = on_gamma_spike
    coordinator.on_heal_complete = on_heal_complete
    coordinator.on_node_joined = on_node_joined

    return coordinator


# =============================================================================
# STANDALONE USAGE
# =============================================================================

def main():
    """Demonstrate mesh integration."""
    print("=" * 60)
    print("CCCE Mesh Integration Test")
    print("=" * 60)
    print()

    # Mock metrics getter
    def get_metrics():
        return {
            'phi': 0.78,
            'lambda': 0.95,
            'gamma': 0.08,
            'xi': (0.95 * LAMBDA_PHI) / 0.08
        }

    # Create coordinator
    coordinator = create_mesh_integration("intent_deduction_orchestrator", get_metrics)

    print("Starting mesh coordinator...")
    if coordinator.start():
        print("Mesh coordinator started")
        print()

        # Emit some telemetry
        for i in range(3):
            capsule = coordinator.emit_telemetry(f"TEST_EVENT_{i}", CRSMPlane.OBSERVATION)
            print(f"Emitted: {capsule.event} [checksum: {capsule.checksum}]")
            time.sleep(0.5)

        print()
        print("Mesh Status:")
        status = coordinator.get_mesh_status()
        print(f"  Running: {status['running']}")
        print(f"  Telemetry Count: {status['telemetry_count']}")
        print(f"  Nodes: {len(status['nodes'])}")

        print()
        print("Stopping mesh coordinator...")
        coordinator.stop()
        print("Done")
    else:
        print("Failed to start mesh coordinator")


if __name__ == "__main__":
    main()
