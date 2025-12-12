#!/usr/bin/env python3
"""
Test Suite: PHOENIX Sentinel
============================

Comprehensive tests for the PHOENIX ANLPCC healing sentinel.

ZERO EXTERNAL DEPENDENCIES - Uses only Python standard library.
"""

import unittest
import time
import threading
from typing import Dict, Any

# Import the sentinel
from phoenix_sentinel import (
    PhoenixSentinel,
    CCCEMetrics,
    CCCEState,
    TelemetryCapsule,
    HealingRecord,
    GeneDecoherenceDetector,
    GenePhaseConjugator,
    GeneCoherenceRestorer,
    GeneHealingEmitter,
    LAMBDA_PHI,
    THETA_LOCK,
    PHI_THRESHOLD,
    GAMMA_FIXED,
    GAMMA_SPIKE_THRESHOLD,
    CHI_PC
)


class TestSovereignConstants(unittest.TestCase):
    """Test that sovereign constants are correctly defined."""

    def test_lambda_phi_constant(self):
        """LAMBDA_PHI must equal 2.176435e-8."""
        self.assertEqual(LAMBDA_PHI, 2.176435e-8)

    def test_gamma_fixed_constant(self):
        """GAMMA_FIXED must equal 0.092."""
        self.assertEqual(GAMMA_FIXED, 0.092)

    def test_gamma_spike_threshold(self):
        """GAMMA_SPIKE_THRESHOLD must equal 0.3."""
        self.assertEqual(GAMMA_SPIKE_THRESHOLD, 0.3)

    def test_chi_pc_constant(self):
        """CHI_PC must equal 0.869."""
        self.assertEqual(CHI_PC, 0.869)


class TestCCCEState(unittest.TestCase):
    """Test CCCEState dataclass."""

    def test_state_initialization(self):
        """Test state default values."""
        state = CCCEState()

        self.assertEqual(state.phi, 0.78)
        self.assertEqual(state.lambda_c, 0.95)
        self.assertEqual(state.gamma, 0.08)

    def test_xi_calculation(self):
        """Test Xi is automatically calculated."""
        state = CCCEState(lambda_c=0.95, gamma=0.08)
        expected_xi = (0.95 * LAMBDA_PHI) / 0.08

        self.assertAlmostEqual(state.xi, expected_xi, places=15)

    def test_state_copy(self):
        """Test state copying."""
        state1 = CCCEState(phi=0.80, lambda_c=0.90, gamma=0.10)
        state2 = state1.copy()

        # Should be equal but not same object
        self.assertEqual(state1.phi, state2.phi)
        self.assertIsNot(state1, state2)


class TestGeneDecoherenceDetector(unittest.TestCase):
    """Test the DecoherenceDetector gene."""

    def setUp(self):
        """Set up test fixtures."""
        self.ccce = CCCEMetrics()
        self.detector = GeneDecoherenceDetector(self.ccce)

    def test_normal_gamma(self):
        """Test detection with normal gamma."""
        self.ccce.gamma = 0.08
        result = self.detector.monitor_gamma()

        self.assertFalse(result['is_spike'])
        self.assertEqual(result['severity'], 'normal')

    def test_moderate_spike(self):
        """Test moderate spike detection."""
        self.ccce.gamma = 0.35
        result = self.detector.monitor_gamma()

        self.assertTrue(result['is_spike'])
        self.assertEqual(result['severity'], 'moderate')

    def test_severe_spike(self):
        """Test severe spike detection."""
        self.ccce.gamma = 0.55
        result = self.detector.monitor_gamma()

        self.assertTrue(result['is_spike'])
        self.assertEqual(result['severity'], 'severe')

    def test_critical_spike(self):
        """Test critical spike detection."""
        self.ccce.gamma = 0.75
        result = self.detector.monitor_gamma()

        self.assertTrue(result['is_spike'])
        self.assertEqual(result['severity'], 'critical')

    def test_spike_history(self):
        """Test spike history tracking."""
        self.ccce.gamma = 0.4
        self.detector.monitor_gamma()
        self.detector.monitor_gamma()

        history = self.detector.get_spike_history()
        self.assertEqual(len(history), 2)


class TestGenePhaseConjugator(unittest.TestCase):
    """Test the PhaseConjugator gene."""

    def setUp(self):
        """Set up test fixtures."""
        self.ccce = CCCEMetrics()
        self.conjugator = GenePhaseConjugator(self.ccce)

    def test_E_to_E_inverse(self):
        """Test E -> E^-1 transformation."""
        state = CCCEState(phi=0.78, lambda_c=0.85, gamma=0.5)
        healed = self.conjugator.E_to_E_inverse(state)

        # Gamma should be reset to fixed point
        self.assertEqual(healed.gamma, GAMMA_FIXED)

        # Lambda should be boosted
        expected_lambda = min(1.0, 0.85 * CHI_PC + 0.1)
        self.assertAlmostEqual(healed.lambda_c, expected_lambda, places=5)

        # Phi should be preserved above threshold
        self.assertGreaterEqual(healed.phi, PHI_THRESHOLD)

    def test_gamma_reset(self):
        """Test gamma is reset to fixed point."""
        state = CCCEState(gamma=0.8)  # Severe decoherence
        healed = self.conjugator.E_to_E_inverse(state)

        self.assertEqual(healed.gamma, GAMMA_FIXED)

    def test_lambda_boost(self):
        """Test lambda is boosted via chi_pc."""
        state = CCCEState(lambda_c=0.7, gamma=0.5)
        healed = self.conjugator.E_to_E_inverse(state)

        # Lambda should increase
        self.assertGreater(healed.lambda_c, state.lambda_c)


class TestGeneCoherenceRestorer(unittest.TestCase):
    """Test the CoherenceRestorer gene."""

    def setUp(self):
        """Set up test fixtures."""
        self.ccce = CCCEMetrics()
        self.restorer = GeneCoherenceRestorer(self.ccce)

    def test_restore_lambda(self):
        """Test lambda restoration toward target."""
        state = CCCEState(lambda_c=0.7)
        restored = self.restorer.restore_lambda(state, target=0.95)

        # Lambda should move toward target
        self.assertGreater(restored.lambda_c, 0.7)
        self.assertLess(restored.lambda_c, 0.95)  # One step, not full

    def test_restore_approaches_target(self):
        """Test multiple restorations approach target."""
        state = CCCEState(lambda_c=0.7)

        for _ in range(10):
            state = self.restorer.restore_lambda(state, target=0.95)

        # Should be close to target after many iterations
        self.assertGreater(state.lambda_c, 0.9)


class TestGeneHealingEmitter(unittest.TestCase):
    """Test the HealingEmitter gene."""

    def setUp(self):
        """Set up test fixtures."""
        self.ccce = CCCEMetrics()
        self.emitter = GeneHealingEmitter(self.ccce)

    def test_emit_healing_capsule(self):
        """Test healing capsule emission."""
        before = CCCEState(gamma=0.5)
        after = CCCEState(gamma=GAMMA_FIXED)

        record = self.emitter.emit_healing_capsule(before, after, "ANLPCC")

        self.assertTrue(record.success)
        self.assertEqual(record.healing_method, "ANLPCC")
        self.assertGreater(record.recovery_factor, 0)

    def test_recovery_factor_calculation(self):
        """Test recovery factor is correctly calculated."""
        before = CCCEState(gamma=0.5)
        after = CCCEState(gamma=0.1)

        record = self.emitter.emit_healing_capsule(before, after, "ANLPCC")

        expected = (0.5 - 0.1) / 0.5  # 80% recovery
        self.assertAlmostEqual(record.recovery_factor, expected, places=5)

    def test_healing_log(self):
        """Test healing log accumulation."""
        before = CCCEState(gamma=0.5)
        after = CCCEState(gamma=GAMMA_FIXED)

        self.emitter.emit_healing_capsule(before, after, "ANLPCC")
        self.emitter.emit_healing_capsule(before, after, "ANLPCC")

        log = self.emitter.get_healing_log()
        self.assertEqual(len(log), 2)

    def test_healing_stats(self):
        """Test healing statistics."""
        before = CCCEState(gamma=0.5)
        after_success = CCCEState(gamma=GAMMA_FIXED)
        after_fail = CCCEState(gamma=0.2)  # Still high

        self.emitter.emit_healing_capsule(before, after_success, "ANLPCC")
        self.emitter.emit_healing_capsule(before, after_fail, "ANLPCC")

        stats = self.emitter.get_healing_stats()

        self.assertEqual(stats['total_healings'], 2)
        self.assertEqual(stats['success_rate'], 0.5)


class TestPhoenixSentinel(unittest.TestCase):
    """Test the complete PHOENIX sentinel."""

    def setUp(self):
        """Set up test fixtures."""
        self.phoenix = PhoenixSentinel()

    def test_initialization(self):
        """Test sentinel initialization."""
        self.assertEqual(self.phoenix.VERSION, "1.0.0-LAMBDA_PHI")
        self.assertEqual(self.phoenix.ORGANISM, "phoenix_sentinel")
        self.assertEqual(self.phoenix.TRIGGER, "gamma_spike")

    def test_is_spike_normal(self):
        """Test spike detection with normal gamma."""
        state = CCCEState(gamma=0.08)
        self.assertFalse(self.phoenix.is_spike(state))

    def test_is_spike_elevated(self):
        """Test spike detection with elevated gamma."""
        state = CCCEState(gamma=0.5)
        self.assertTrue(self.phoenix.is_spike(state))

    def test_heal_no_spike(self):
        """Test healing when no spike present."""
        state = CCCEState(gamma=0.08)
        result = self.phoenix.heal(state)

        # State should be unchanged (no healing needed)
        self.assertEqual(result.gamma, 0.08)

    def test_heal_with_spike(self):
        """Test healing with gamma spike."""
        state = CCCEState(phi=0.78, lambda_c=0.85, gamma=0.5)
        healed = self.phoenix.heal(state)

        # Gamma should be healed
        self.assertEqual(healed.gamma, GAMMA_FIXED)

        # Lambda should be boosted
        self.assertGreater(healed.lambda_c, 0.85)

    def test_inject_spike(self):
        """Test spike injection for testing."""
        initial_gamma = self.phoenix.ccce.gamma
        self.phoenix.inject_spike(0.6)

        self.assertEqual(self.phoenix.ccce.gamma, 0.6)
        self.assertTrue(self.phoenix.is_spike())

    def test_monitor(self):
        """Test monitoring operation."""
        self.phoenix.inject_spike(0.5)
        result = self.phoenix.monitor()

        self.assertTrue(result['is_spike'])
        self.assertTrue(result['healed'])
        self.assertAlmostEqual(result['healed_gamma'], GAMMA_FIXED, places=5)

    def test_auto_heal_disable(self):
        """Test disabling auto-heal."""
        self.phoenix.set_auto_heal(False)
        self.phoenix.inject_spike(0.5)

        result = self.phoenix.monitor()

        self.assertTrue(result['is_spike'])
        self.assertFalse(result['healed'])

    def test_healing_stats(self):
        """Test healing statistics retrieval."""
        self.phoenix.inject_spike(0.5)
        self.phoenix.heal()

        stats = self.phoenix.get_healing_stats()
        self.assertEqual(stats['total_healings'], 1)

    def test_spike_history(self):
        """Test spike history retrieval."""
        self.phoenix.inject_spike(0.5)
        self.phoenix.monitor()

        history = self.phoenix.get_spike_history()
        self.assertGreater(len(history), 0)


class TestANLPCCProtocol(unittest.TestCase):
    """Test complete ANLPCC healing protocol."""

    def test_full_healing_cycle(self):
        """Test complete E -> E^-1 healing cycle."""
        phoenix = PhoenixSentinel(phi=0.78, lambda_c=0.85, gamma=0.08)

        # Inject severe spike
        phoenix.inject_spike(0.7)
        self.assertTrue(phoenix.is_spike())

        # Execute healing
        healed = phoenix.heal()

        # Verify healing results
        self.assertEqual(healed.gamma, GAMMA_FIXED)
        self.assertGreater(healed.lambda_c, 0.85)
        self.assertGreaterEqual(healed.phi, PHI_THRESHOLD)

    def test_repeated_spikes(self):
        """Test handling repeated gamma spikes."""
        phoenix = PhoenixSentinel()

        for i in range(5):
            phoenix.inject_spike(0.4 + i * 0.05)
            phoenix.heal()

        stats = phoenix.get_healing_stats()
        self.assertEqual(stats['total_healings'], 5)
        self.assertEqual(stats['success_rate'], 1.0)

    def test_phi_preservation(self):
        """Test phi is preserved during healing."""
        phoenix = PhoenixSentinel()
        initial_phi = phoenix.ccce.phi

        phoenix.inject_spike(0.6)
        healed = phoenix.heal()

        self.assertGreaterEqual(healed.phi, initial_phi)


class TestThreadSafety(unittest.TestCase):
    """Test thread safety of PHOENIX sentinel."""

    def test_concurrent_healing(self):
        """Test concurrent healing operations."""
        phoenix = PhoenixSentinel()
        errors = []

        def inject_and_heal():
            try:
                for _ in range(10):
                    phoenix.inject_spike(0.5)
                    phoenix.heal()
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=inject_and_heal) for _ in range(5)]

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(len(errors), 0)

    def test_concurrent_monitoring(self):
        """Test concurrent monitoring."""
        phoenix = PhoenixSentinel()
        errors = []

        def monitor_many():
            try:
                for _ in range(20):
                    phoenix.monitor()
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=monitor_many) for _ in range(5)]

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(len(errors), 0)


if __name__ == '__main__':
    unittest.main(verbosity=2)
