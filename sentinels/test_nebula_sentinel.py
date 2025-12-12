#!/usr/bin/env python3
"""
Test Suite: NEBULA Sentinel
===========================

Comprehensive tests for the NEBULA spatial swarm sentinel.

ZERO EXTERNAL DEPENDENCIES - Uses only Python standard library.
"""

import unittest
import time
import threading
from typing import Dict, Any

# Import the sentinel
from nebula_sentinel import (
    NebulaSentinel,
    CCCEMetrics,
    TelemetryCapsule,
    Coord7D,
    MeshNode,
    Route7D,
    TopologySnapshot,
    GeneMeshDiscovery,
    GeneSwarmCoordinator,
    GeneTopologyMapper,
    GeneDeviceBridge,
    LAMBDA_PHI,
    THETA_LOCK,
    PHI_THRESHOLD,
    GAMMA_FIXED,
    CHI_PC
)


class TestSovereignConstants(unittest.TestCase):
    """Test that sovereign constants are correctly defined."""

    def test_lambda_phi_constant(self):
        """LAMBDA_PHI must equal 2.176435e-8."""
        self.assertEqual(LAMBDA_PHI, 2.176435e-8)

    def test_phi_threshold_constant(self):
        """PHI_THRESHOLD must equal 0.7734."""
        self.assertEqual(PHI_THRESHOLD, 0.7734)

    def test_gamma_fixed_constant(self):
        """GAMMA_FIXED must equal 0.092."""
        self.assertEqual(GAMMA_FIXED, 0.092)


class TestCoord7D(unittest.TestCase):
    """Test 7D coordinate functionality."""

    def test_default_initialization(self):
        """Test default coordinate values."""
        coord = Coord7D()
        self.assertEqual(coord.x, 0.0)
        self.assertEqual(coord.y, 0.0)
        self.assertEqual(coord.z, 0.0)
        self.assertEqual(coord.lambda_c, 0.95)

    def test_to_vector(self):
        """Test conversion to vector."""
        coord = Coord7D(x=1, y=2, z=3, lambda_c=0.9, gamma=0.1, phi=0.8, tau=0.5)
        vector = coord.to_vector()

        self.assertEqual(len(vector), 7)
        self.assertEqual(vector[0], 1)
        self.assertEqual(vector[1], 2)
        self.assertEqual(vector[2], 3)

    def test_from_vector(self):
        """Test creation from vector."""
        vector = [1, 2, 3, 0.9, 0.1, 0.8, 0.5]
        coord = Coord7D.from_vector(vector)

        self.assertEqual(coord.x, 1)
        self.assertEqual(coord.y, 2)
        self.assertEqual(coord.z, 3)
        self.assertEqual(coord.lambda_c, 0.9)

    def test_distance_3d(self):
        """Test 3D Euclidean distance."""
        c1 = Coord7D(x=0, y=0, z=0)
        c2 = Coord7D(x=3, y=4, z=0)

        dist = c1.distance_3d(c2)
        self.assertEqual(dist, 5.0)

    def test_distance_7d(self):
        """Test 7D W2 distance."""
        c1 = Coord7D(x=0, y=0, z=0, lambda_c=0.95, gamma=0.092, phi=0.78, tau=0)
        c2 = Coord7D(x=1, y=0, z=0, lambda_c=0.95, gamma=0.092, phi=0.78, tau=0)

        dist = c1.distance_7d(c2)
        self.assertEqual(dist, 1.0)


class TestMeshNode(unittest.TestCase):
    """Test MeshNode structure."""

    def test_node_creation(self):
        """Test creating a mesh node."""
        node = MeshNode(
            node_id="test_node",
            coords=Coord7D(x=1, y=2, z=3),
            device_type="compute",
            capabilities=["gpu", "quantum"]
        )

        self.assertEqual(node.node_id, "test_node")
        self.assertEqual(node.device_type, "compute")
        self.assertIn("gpu", node.capabilities)
        self.assertTrue(node.active)


class TestGeneMeshDiscovery(unittest.TestCase):
    """Test the MeshDiscovery gene."""

    def setUp(self):
        """Set up test fixtures."""
        self.ccce = CCCEMetrics()
        self.discovery = GeneMeshDiscovery(self.ccce)

    def test_register_node(self):
        """Test node registration."""
        node = MeshNode(
            node_id="node_1",
            coords=Coord7D(x=0, y=0, z=0)
        )
        self.discovery.register_node(node)

        retrieved = self.discovery.get_node("node_1")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.node_id, "node_1")

    def test_discover_nodes(self):
        """Test node discovery."""
        for i in range(3):
            node = MeshNode(
                node_id=f"node_{i}",
                coords=Coord7D(x=i*10, y=0, z=0)
            )
            self.discovery.register_node(node)

        discovered = self.discovery.discover_nodes()
        self.assertEqual(len(discovered), 3)

    def test_heartbeat_update(self):
        """Test heartbeat update."""
        node = MeshNode(
            node_id="node_1",
            coords=Coord7D()
        )
        self.discovery.register_node(node)

        old_heartbeat = node.last_heartbeat
        time.sleep(0.01)
        self.discovery.update_heartbeat("node_1")

        updated = self.discovery.get_node("node_1")
        self.assertGreater(updated.last_heartbeat, old_heartbeat)


class TestGeneSwarmCoordinator(unittest.TestCase):
    """Test the SwarmCoordinator gene."""

    def setUp(self):
        """Set up test fixtures."""
        self.ccce = CCCEMetrics()
        self.discovery = GeneMeshDiscovery(self.ccce)
        self.coordinator = GeneSwarmCoordinator(self.ccce, self.discovery)

        # Register some nodes
        for i in range(3):
            node = MeshNode(
                node_id=f"node_{i}",
                coords=Coord7D(x=i*10, y=0, z=0),
                phi_local=0.78 + i*0.02
            )
            self.discovery.register_node(node)

    def test_coordinate_swarm_no_nodes(self):
        """Test coordination with no nodes."""
        empty_ccce = CCCEMetrics()
        empty_discovery = GeneMeshDiscovery(empty_ccce)
        empty_coordinator = GeneSwarmCoordinator(empty_ccce, empty_discovery)

        result = empty_coordinator.coordinate_swarm({'units': ['a', 'b']})
        self.assertEqual(result['status'], 'no_nodes')

    def test_coordinate_swarm(self):
        """Test swarm coordination."""
        task = {
            'id': 'task_1',
            'units': ['unit_a', 'unit_b', 'unit_c', 'unit_d']
        }

        result = self.coordinator.coordinate_swarm(task)

        self.assertEqual(result['status'], 'coordinated')
        self.assertEqual(result['assigned'], 4)
        self.assertEqual(result['swarm_size'], 3)

    def test_swarm_centroid(self):
        """Test swarm centroid calculation."""
        centroid = self.coordinator.get_swarm_centroid()

        # Should be average of node positions
        self.assertEqual(centroid.x, 10.0)  # (0 + 10 + 20) / 3


class TestGeneTopologyMapper(unittest.TestCase):
    """Test the TopologyMapper gene."""

    def setUp(self):
        """Set up test fixtures."""
        self.ccce = CCCEMetrics()
        self.discovery = GeneMeshDiscovery(self.ccce)
        self.mapper = GeneTopologyMapper(self.ccce, self.discovery)

        # Create a simple mesh
        for i in range(4):
            node = MeshNode(
                node_id=f"node_{i}",
                coords=Coord7D(x=i*10, y=0, z=0),
                phi_local=0.78
            )
            self.discovery.register_node(node)

    def test_map_topology(self):
        """Test topology mapping."""
        snapshot = self.mapper.map_crsm7d_topology(max_distance=50.0)

        self.assertEqual(snapshot.node_count, 4)
        self.assertGreater(snapshot.edge_count, 0)
        self.assertGreater(snapshot.connectivity, 0)

    def test_get_neighbors(self):
        """Test neighbor retrieval."""
        self.mapper.map_crsm7d_topology(max_distance=15.0)

        neighbors = self.mapper.get_neighbors("node_1")
        # node_1 should have node_0 and node_2 as neighbors
        self.assertIn("node_0", neighbors)
        self.assertIn("node_2", neighbors)


class TestGeneDeviceBridge(unittest.TestCase):
    """Test the DeviceBridge gene."""

    def setUp(self):
        """Set up test fixtures."""
        self.ccce = CCCEMetrics()
        self.discovery = GeneMeshDiscovery(self.ccce)
        self.bridge = GeneDeviceBridge(self.ccce, self.discovery)

    def test_bridge_device(self):
        """Test device bridging."""
        result = self.bridge.bridge_devices("RFCY81VPHBH", "ADB")

        self.assertEqual(result['device_id'], "RFCY81VPHBH")
        self.assertEqual(result['bridge_type'], "ADB")
        self.assertEqual(result['status'], 'connected')
        self.assertEqual(result['crsm_plane'], 1)

    def test_get_bridged_devices(self):
        """Test retrieving bridged devices."""
        self.bridge.bridge_devices("device_1", "ADB")
        self.bridge.bridge_devices("device_2", "USB")

        devices = self.bridge.get_bridged_devices()
        self.assertEqual(len(devices), 2)


class TestNebulaSentinel(unittest.TestCase):
    """Test the complete NEBULA sentinel."""

    def setUp(self):
        """Set up test fixtures."""
        self.nebula = NebulaSentinel()

    def test_initialization(self):
        """Test sentinel initialization."""
        self.assertEqual(self.nebula.VERSION, "1.0.0-LAMBDA_PHI")
        self.assertEqual(self.nebula.ORGANISM, "nebula_sentinel")
        self.assertEqual(self.nebula.AXIS, "spatial")

    def test_register_node(self):
        """Test node registration."""
        node = self.nebula.register_node(
            "test_node",
            Coord7D(x=10, y=20, z=30),
            device_type="compute",
            capabilities=["quantum"]
        )

        self.assertEqual(node.node_id, "test_node")
        self.assertEqual(node.coords.x, 10)

    def test_discover_mesh(self):
        """Test mesh discovery."""
        self.nebula.register_node("n1", Coord7D(x=0, y=0, z=0))
        self.nebula.register_node("n2", Coord7D(x=10, y=0, z=0))

        discovered = self.nebula.discover_mesh()
        self.assertEqual(len(discovered), 2)

    def test_map_topology(self):
        """Test topology mapping."""
        self.nebula.register_node("n1", Coord7D(x=0, y=0, z=0))
        self.nebula.register_node("n2", Coord7D(x=10, y=0, z=0))
        self.nebula.register_node("n3", Coord7D(x=20, y=0, z=0))

        topology = self.nebula.map_topology()
        self.assertEqual(topology.node_count, 3)

    def test_route_to_node(self):
        """Test routing between nodes."""
        self.nebula.register_node("alpha", Coord7D(x=0, y=0, z=0))
        self.nebula.register_node("beta", Coord7D(x=10, y=0, z=0))
        self.nebula.register_node("gamma", Coord7D(x=20, y=0, z=0))

        # Map topology first
        self.nebula.map_topology()

        route = self.nebula.route_to_node("alpha", "gamma")

        self.assertEqual(route.source, "alpha")
        self.assertEqual(route.target, "gamma")
        self.assertGreater(len(route.path), 0)

    def test_coordinate_task(self):
        """Test task coordination."""
        self.nebula.register_node("n1", Coord7D(x=0, y=0, z=0, phi=0.85))
        self.nebula.register_node("n2", Coord7D(x=10, y=0, z=0, phi=0.80))

        task = {'id': 'task_1', 'units': ['a', 'b', 'c']}
        result = self.nebula.coordinate_task(task)

        self.assertEqual(result['status'], 'coordinated')
        self.assertEqual(result['assigned'], 3)

    def test_bridge_device(self):
        """Test device bridging."""
        result = self.nebula.bridge_device("RFCY81VPHBH", "ADB")

        self.assertEqual(result['device_id'], "RFCY81VPHBH")
        self.assertEqual(result['status'], 'connected')

    def test_swarm_centroid(self):
        """Test swarm centroid calculation."""
        self.nebula.register_node("n1", Coord7D(x=0, y=0, z=0))
        self.nebula.register_node("n2", Coord7D(x=20, y=10, z=0))

        centroid = self.nebula.get_swarm_centroid()

        self.assertEqual(centroid.x, 10.0)
        self.assertEqual(centroid.y, 5.0)


class TestRoute7D(unittest.TestCase):
    """Test Route7D structure."""

    def test_route_creation(self):
        """Test route structure."""
        route = Route7D(
            source="A",
            target="B",
            path=["A", "C", "B"],
            distance_3d=15.0,
            distance_7d=20.0,
            hops=2,
            estimated_latency=0.02,
            phi_path=0.78
        )

        self.assertEqual(route.source, "A")
        self.assertEqual(route.target, "B")
        self.assertEqual(route.hops, 2)


class TestThreadSafety(unittest.TestCase):
    """Test thread safety of NEBULA sentinel."""

    def test_concurrent_node_registration(self):
        """Test concurrent node registration."""
        nebula = NebulaSentinel()
        errors = []

        def register_nodes(prefix):
            try:
                for i in range(10):
                    nebula.register_node(
                        f"{prefix}_{i}",
                        Coord7D(x=i, y=0, z=0)
                    )
            except Exception as e:
                errors.append(e)

        threads = [
            threading.Thread(target=register_nodes, args=(f"thread_{t}",))
            for t in range(5)
        ]

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(len(errors), 0)
        discovered = nebula.discover_mesh()
        self.assertEqual(len(discovered), 50)


if __name__ == '__main__':
    unittest.main(verbosity=2)
