#!/usr/bin/env python3
"""
Test Suite: AETHER Sentinel
===========================

Comprehensive tests for the AETHER network relay sentinel.

ZERO EXTERNAL DEPENDENCIES - Uses only Python standard library.
"""

import unittest
import time
import threading
from typing import Dict, Any, List

# Import the sentinel
from aether_sentinel import (
    AetherSentinel,
    CCCEMetrics,
    TelemetryCapsule,
    Message,
    Channel,
    SignalRoute,
    GeneTelemetryAggregator,
    GeneSignalRelay,
    GeneBroadcastHub,
    GeneChannelManager,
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


class TestMessage(unittest.TestCase):
    """Test Message dataclass."""

    def test_message_creation(self):
        """Test message initialization."""
        msg = Message(
            id="msg_1",
            channel="test",
            sender="test_sender",
            payload={'data': 'value'},
            timestamp=time.time()
        )

        self.assertEqual(msg.id, "msg_1")
        self.assertEqual(msg.channel, "test")
        self.assertEqual(len(msg.checksum), 16)

    def test_checksum_generation(self):
        """Test checksum is automatically generated."""
        msg = Message(
            id="msg_1",
            channel="test",
            sender="sender",
            payload={'key': 'value'},
            timestamp=time.time()
        )

        self.assertIsNotNone(msg.checksum)
        self.assertEqual(len(msg.checksum), 16)


class TestGeneTelemetryAggregator(unittest.TestCase):
    """Test the TelemetryAggregator gene."""

    def setUp(self):
        """Set up test fixtures."""
        self.ccce = CCCEMetrics()
        self.aggregator = GeneTelemetryAggregator(self.ccce)

    def test_aggregate_empty(self):
        """Test aggregation with no capsules."""
        result = self.aggregator.aggregate_capsules([])

        self.assertEqual(result['count'], 0)
        self.assertFalse(result['aggregated'])

    def test_aggregate_capsules(self):
        """Test aggregating multiple capsules."""
        capsules = [
            TelemetryCapsule.create(
                organism='test_1',
                event='EVENT_A',
                phi=0.78,
                lambda_c=0.95,
                gamma=0.08,
                xi=1.0
            ),
            TelemetryCapsule.create(
                organism='test_2',
                event='EVENT_B',
                phi=0.80,
                lambda_c=0.96,
                gamma=0.07,
                xi=1.1
            )
        ]

        result = self.aggregator.aggregate_capsules(capsules)

        self.assertEqual(result['count'], 2)
        self.assertTrue(result['aggregated'])
        self.assertAlmostEqual(result['metrics']['phi_avg'], 0.79, places=2)

    def test_aggregation_by_organism(self):
        """Test aggregation groups by organism."""
        capsules = [
            TelemetryCapsule.create('org_a', 'E1', 0.78, 0.95, 0.08, 1.0),
            TelemetryCapsule.create('org_a', 'E2', 0.79, 0.96, 0.07, 1.1),
            TelemetryCapsule.create('org_b', 'E1', 0.80, 0.97, 0.06, 1.2)
        ]

        result = self.aggregator.aggregate_capsules(capsules)

        self.assertIn('org_a', result['by_organism'])
        self.assertIn('org_b', result['by_organism'])
        self.assertEqual(result['by_organism']['org_a'], 2)
        self.assertEqual(result['by_organism']['org_b'], 1)

    def test_buffer_management(self):
        """Test buffer size management."""
        # Generate many capsules
        capsules = [
            TelemetryCapsule.create(f'org_{i}', 'EVENT', 0.78, 0.95, 0.08, 1.0)
            for i in range(100)
        ]

        for _ in range(15):  # Aggregate 1500 capsules
            self.aggregator.aggregate_capsules(capsules)

        buffer = self.aggregator.get_buffer()
        self.assertLessEqual(len(buffer), 1000)


class TestGeneSignalRelay(unittest.TestCase):
    """Test the SignalRelay gene."""

    def setUp(self):
        """Set up test fixtures."""
        self.ccce = CCCEMetrics()
        self.relay = GeneSignalRelay(self.ccce)

    def test_relay_signal(self):
        """Test signal relay."""
        result = self.relay.relay_signals(
            source="node_a",
            destination="node_b",
            signal={'action': 'ping'}
        )

        self.assertEqual(result['status'], 'relayed')
        self.assertTrue(result['relayed'])
        self.assertIn('node_a', result['route'])
        self.assertIn('node_b', result['route'])

    def test_route_creation(self):
        """Test route is created on first relay."""
        self.relay.relay_signals("a", "b", {'test': True})
        route = self.relay.get_route("a", "b")

        self.assertIsNotNone(route)
        self.assertEqual(route.source, "a")
        self.assertEqual(route.destination, "b")
        self.assertTrue(route.active)

    def test_disable_route(self):
        """Test route disabling."""
        self.relay.relay_signals("a", "b", {'test': True})
        self.relay.disable_route("a", "b")

        result = self.relay.relay_signals("a", "b", {'test': True})
        self.assertEqual(result['status'], 'route_inactive')
        self.assertFalse(result['relayed'])


class TestGeneBroadcastHub(unittest.TestCase):
    """Test the BroadcastHub gene."""

    def setUp(self):
        """Set up test fixtures."""
        self.ccce = CCCEMetrics()
        self.hub = GeneBroadcastHub(self.ccce)

    def test_register_node(self):
        """Test node registration."""
        self.hub.register_node("node_1")
        self.hub.register_node("node_2")

        nodes = self.hub.get_registered_nodes()
        self.assertIn("node_1", nodes)
        self.assertIn("node_2", nodes)

    def test_unregister_node(self):
        """Test node unregistration."""
        self.hub.register_node("node_1")
        self.hub.unregister_node("node_1")

        nodes = self.hub.get_registered_nodes()
        self.assertNotIn("node_1", nodes)

    def test_broadcast(self):
        """Test broadcast to registered nodes."""
        self.hub.register_node("node_1")
        self.hub.register_node("node_2")
        self.hub.register_node("node_3")

        msg = Message(
            id="msg_1",
            channel="global",
            sender="test",
            payload={'data': 'test'},
            timestamp=time.time()
        )

        result = self.hub.broadcast_to_mesh(msg)

        self.assertEqual(result['targets'], 3)
        self.assertEqual(result['delivered'], 3)


class TestGeneChannelManager(unittest.TestCase):
    """Test the ChannelManager gene."""

    def setUp(self):
        """Set up test fixtures."""
        self.ccce = CCCEMetrics()
        self.manager = GeneChannelManager(self.ccce)

    def test_create_channel(self):
        """Test channel creation."""
        channel = self.manager.create_channel("test_channel")

        self.assertEqual(channel.name, "test_channel")
        self.assertEqual(len(channel.subscribers), 0)

    def test_subscribe(self):
        """Test subscription."""
        self.manager.create_channel("test")
        self.manager.subscribe("test", "subscriber_1")

        channels = self.manager.get_channels()
        self.assertIn("test", channels)

    def test_subscribe_with_callback(self):
        """Test subscription with callback."""
        received = []

        def callback(msg):
            received.append(msg)

        self.manager.subscribe("test", "sub_1", callback)

        msg = Message(
            id="msg_1",
            channel="test",
            sender="sender",
            payload={'data': 'test'},
            timestamp=time.time()
        )

        self.manager.publish("test", msg)
        self.assertEqual(len(received), 1)

    def test_publish(self):
        """Test message publishing."""
        self.manager.create_channel("test")
        self.manager.subscribe("test", "sub_1")

        msg = Message(
            id="msg_1",
            channel="test",
            sender="sender",
            payload={'data': 'test'},
            timestamp=time.time()
        )

        result = self.manager.publish("test", msg)

        self.assertEqual(result['status'], 'published')
        self.assertEqual(result['subscribers'], 1)

    def test_publish_nonexistent_channel(self):
        """Test publishing to nonexistent channel."""
        msg = Message(
            id="msg_1",
            channel="fake",
            sender="sender",
            payload={},
            timestamp=time.time()
        )

        result = self.manager.publish("fake", msg)
        self.assertEqual(result['status'], 'channel_not_found')

    def test_channel_stats(self):
        """Test channel statistics."""
        self.manager.create_channel("test")
        self.manager.subscribe("test", "sub_1")
        self.manager.subscribe("test", "sub_2")

        msg = Message("m1", "test", "s", {}, time.time())
        self.manager.publish("test", msg)

        stats = self.manager.get_channel_stats("test")

        self.assertEqual(stats['name'], "test")
        self.assertEqual(stats['subscribers'], 2)
        self.assertEqual(stats['message_count'], 1)


class TestAetherSentinel(unittest.TestCase):
    """Test the complete AETHER sentinel."""

    def setUp(self):
        """Set up test fixtures."""
        self.aether = AetherSentinel()

    def test_initialization(self):
        """Test sentinel initialization."""
        self.assertEqual(self.aether.VERSION, "1.0.0-LAMBDA_PHI")
        self.assertEqual(self.aether.ORGANISM, "aether_sentinel")
        self.assertEqual(self.aether.AXIS, "communication")

    def test_broadcast(self):
        """Test broadcast operation."""
        self.aether.register_node("node_1")
        self.aether.register_node("node_2")

        result = self.aether.broadcast(
            {'type': 'test', 'data': 'hello'},
            channel="global"
        )

        self.assertIn('message_id', result)
        self.assertEqual(result['channel'], 'global')

    def test_subscribe(self):
        """Test subscribe operation."""
        received = []

        def callback(msg):
            received.append(msg)

        sub_id = self.aether.subscribe("telemetry", callback)

        self.assertIsNotNone(sub_id)

        # Broadcast to channel
        self.aether.broadcast({'test': True}, channel="telemetry")
        self.assertGreater(len(received), 0)

    def test_relay(self):
        """Test signal relay."""
        result = self.aether.relay("source", "dest", {'action': 'ping'})

        self.assertEqual(result['status'], 'relayed')
        self.assertTrue(result['relayed'])

    def test_register_node(self):
        """Test node registration."""
        self.aether.register_node("node_1")
        self.aether.register_node("node_2")

        nodes = self.aether.get_registered_nodes()
        self.assertEqual(len(nodes), 2)

    def test_unregister_node(self):
        """Test node unregistration."""
        self.aether.register_node("node_1")
        self.aether.unregister_node("node_1")

        nodes = self.aether.get_registered_nodes()
        self.assertNotIn("node_1", nodes)

    def test_create_channel(self):
        """Test channel creation."""
        channel = self.aether.create_channel("custom")

        self.assertEqual(channel.name, "custom")

    def test_get_channels(self):
        """Test getting channel list."""
        self.aether.create_channel("ch1")
        self.aether.create_channel("ch2")

        channels = self.aether.get_channels()
        self.assertIn("ch1", channels)
        self.assertIn("ch2", channels)

    def test_emit_telemetry(self):
        """Test telemetry emission."""
        capsule = TelemetryCapsule.create(
            organism='test',
            event='TEST',
            phi=0.78,
            lambda_c=0.95,
            gamma=0.08,
            xi=1.0
        )

        result = self.aether.emit_telemetry(capsule)

        self.assertIn('count', result)
        self.assertTrue(result['aggregated'])


class TestPubSubIntegration(unittest.TestCase):
    """Test pub/sub integration scenarios."""

    def test_multiple_subscribers(self):
        """Test multiple subscribers on same channel."""
        aether = AetherSentinel()
        received_1 = []
        received_2 = []

        aether.subscribe("events", lambda m: received_1.append(m), "sub_1")
        aether.subscribe("events", lambda m: received_2.append(m), "sub_2")

        aether.broadcast({'event': 'test'}, channel="events")

        self.assertEqual(len(received_1), 1)
        self.assertEqual(len(received_2), 1)

    def test_channel_isolation(self):
        """Test channels are isolated."""
        aether = AetherSentinel()
        ch1_received = []
        ch2_received = []

        aether.subscribe("ch1", lambda m: ch1_received.append(m), "sub_1")
        aether.subscribe("ch2", lambda m: ch2_received.append(m), "sub_2")

        aether.broadcast({'target': 'ch1'}, channel="ch1")

        self.assertEqual(len(ch1_received), 1)
        self.assertEqual(len(ch2_received), 0)


class TestThreadSafety(unittest.TestCase):
    """Test thread safety of AETHER sentinel."""

    def test_concurrent_broadcasts(self):
        """Test concurrent broadcast operations."""
        aether = AetherSentinel()
        aether.register_node("node_1")
        aether.register_node("node_2")
        errors = []

        def broadcast_many():
            try:
                for i in range(20):
                    aether.broadcast({'index': i}, channel="global")
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=broadcast_many) for _ in range(5)]

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(len(errors), 0)

    def test_concurrent_subscriptions(self):
        """Test concurrent subscription operations."""
        aether = AetherSentinel()
        errors = []

        def subscribe_many(prefix):
            try:
                for i in range(10):
                    aether.subscribe(f"channel_{i}", lambda m: None, f"{prefix}_{i}")
            except Exception as e:
                errors.append(e)

        threads = [
            threading.Thread(target=subscribe_many, args=(f"thread_{t}",))
            for t in range(5)
        ]

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(len(errors), 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
