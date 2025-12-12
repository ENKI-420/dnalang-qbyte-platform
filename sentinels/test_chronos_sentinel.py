#!/usr/bin/env python3
"""
Test Suite: CHRONOS Sentinel
============================

Comprehensive tests for the CHRONOS temporal evolution sentinel.

ZERO EXTERNAL DEPENDENCIES - Uses only Python standard library.
"""

import unittest
import time
import threading
from typing import Dict, Any

# Import the sentinel
from chronos_sentinel import (
    ChronosSentinel,
    CCCEMetrics,
    TelemetryCapsule,
    EvolutionCycle,
    CausalFoliation,
    LineageRecord,
    GeneEvolutionScheduler,
    GeneAutopoieticTimer,
    GeneCausalFoliation,
    GeneLineageTracker,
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

    def test_theta_lock_constant(self):
        """THETA_LOCK must equal 51.843."""
        self.assertEqual(THETA_LOCK, 51.843)

    def test_phi_threshold_constant(self):
        """PHI_THRESHOLD must equal 0.7734."""
        self.assertEqual(PHI_THRESHOLD, 0.7734)

    def test_gamma_fixed_constant(self):
        """GAMMA_FIXED must equal 0.092."""
        self.assertEqual(GAMMA_FIXED, 0.092)

    def test_chi_pc_constant(self):
        """CHI_PC must equal 0.869."""
        self.assertEqual(CHI_PC, 0.869)


class TestCCCEMetrics(unittest.TestCase):
    """Test CCCE metrics tracking for CHRONOS."""

    def setUp(self):
        """Set up test fixtures."""
        self.ccce = CCCEMetrics(phi=0.78, lambda_c=0.95, gamma=0.08)

    def test_initial_metrics(self):
        """Test initial metric values."""
        self.assertGreaterEqual(self.ccce.phi, PHI_THRESHOLD)
        self.assertLessEqual(self.ccce.lambda_c, 1.0)
        self.assertGreater(self.ccce.gamma, 0)

    def test_xi_calculation(self):
        """Test Xi = (Lambda * LAMBDA_PHI) / Gamma."""
        expected_xi = (self.ccce.lambda_c * LAMBDA_PHI) / self.ccce.gamma
        self.assertAlmostEqual(self.ccce.xi, expected_xi, places=15)

    def test_phi_floor_enforcement(self):
        """Test that phi cannot go below PHI_THRESHOLD."""
        self.ccce.phi = 0.5  # Below threshold
        self.assertEqual(self.ccce.phi, PHI_THRESHOLD)

    def test_lambda_ceiling_enforcement(self):
        """Test that lambda cannot exceed 1.0."""
        self.ccce.lambda_c = 1.5  # Above ceiling
        self.assertEqual(self.ccce.lambda_c, 1.0)

    def test_telemetry_emission(self):
        """Test telemetry capsule emission."""
        capsule = self.ccce.emit_telemetry('TEST_EVENT', {'test': 'data'})

        self.assertEqual(capsule.organism, 'chronos_sentinel')
        self.assertEqual(capsule.event, 'TEST_EVENT')
        self.assertIn('test', capsule.data)
        self.assertEqual(len(capsule.checksum), 16)


class TestGeneEvolutionScheduler(unittest.TestCase):
    """Test the EvolutionScheduler gene."""

    def setUp(self):
        """Set up test fixtures."""
        self.ccce = CCCEMetrics()
        self.scheduler = GeneEvolutionScheduler(self.ccce)

    def test_schedule_cycle(self):
        """Test scheduling an evolution cycle."""
        cycle = self.scheduler.schedule_evolution_cycle(delay=0.0)

        self.assertIn('id', cycle)
        self.assertIn('scheduled_time', cycle)
        self.assertEqual(cycle['status'], 'pending')

    def test_get_pending_cycles(self):
        """Test retrieving pending cycles."""
        # Schedule with no delay (immediately due)
        self.scheduler.schedule_evolution_cycle(delay=0.0)
        time.sleep(0.01)  # Ensure time passes

        pending = self.scheduler.get_pending_cycles()
        self.assertGreater(len(pending), 0)

    def test_mark_cycle_complete(self):
        """Test marking a cycle as complete."""
        cycle = self.scheduler.schedule_evolution_cycle(delay=0.0)
        self.scheduler.mark_cycle_complete(cycle['id'])

        # Verify it's no longer pending
        time.sleep(0.01)
        pending = self.scheduler.get_pending_cycles()
        pending_ids = [c['id'] for c in pending]
        self.assertNotIn(cycle['id'], pending_ids)


class TestGeneAutopoieticTimer(unittest.TestCase):
    """Test the AutopoieticTimer gene."""

    def setUp(self):
        """Set up test fixtures."""
        self.ccce = CCCEMetrics()
        self.timer = GeneAutopoieticTimer(self.ccce)

    def test_U_L_U_transformation(self):
        """Test U_{k+1} = L[U_k] transformation."""
        initial_state = {
            'phi': 0.78,
            'lambda': 0.90,
            'gamma': 0.15
        }

        result = self.timer.trigger_U_L_U(initial_state)

        # Lambda should increase (approaching 1.0)
        self.assertGreater(result['lambda'], initial_state['lambda'])

        # Gamma should decrease (approaching GAMMA_FIXED)
        self.assertLess(result['gamma'], initial_state['gamma'])

        # Phi should increase (approaching 1.0)
        self.assertGreater(result['phi'], initial_state['phi'])

        # Xi should be calculated
        self.assertIn('xi', result)

    def test_recursion_limit(self):
        """Test that recursion depth is tracked and limited."""
        state = {'phi': 0.78, 'lambda': 0.90, 'gamma': 0.15}

        # Run many iterations
        for _ in range(105):
            state = self.timer.trigger_U_L_U(state)

        # Should have hit max recursion
        self.assertEqual(self.timer._recursion_depth, 100)

    def test_reset_recursion(self):
        """Test recursion counter reset."""
        state = {'phi': 0.78, 'lambda': 0.90, 'gamma': 0.15}
        self.timer.trigger_U_L_U(state)
        self.timer.trigger_U_L_U(state)

        self.timer.reset_recursion()
        self.assertEqual(self.timer._recursion_depth, 0)


class TestGeneCausalFoliation(unittest.TestCase):
    """Test the CausalFoliation gene."""

    def setUp(self):
        """Set up test fixtures."""
        self.ccce = CCCEMetrics()
        self.foliation = GeneCausalFoliation(self.ccce)

    def test_advance_tau(self):
        """Test tau advancement."""
        initial_tau = self.foliation.tau
        new_tau = self.foliation.advance_tau(0.1)

        self.assertAlmostEqual(new_tau, initial_tau + 0.1, places=10)

    def test_foliation_leaves(self):
        """Test that foliation leaves are recorded."""
        for i in range(5):
            self.foliation.advance_tau(0.1)

        foliation = self.foliation.get_foliation()
        self.assertEqual(len(foliation.leaves), 5)

    def test_phi_per_leaf_tracking(self):
        """Test phi is tracked per leaf."""
        self.foliation.advance_tau(0.1)
        foliation = self.foliation.get_foliation()

        self.assertIn(0, foliation.phi_per_leaf)
        self.assertEqual(foliation.phi_per_leaf[0], self.ccce.phi)


class TestGeneLineageTracker(unittest.TestCase):
    """Test the LineageTracker gene."""

    def setUp(self):
        """Set up test fixtures."""
        self.ccce = CCCEMetrics()
        self.tracker = GeneLineageTracker(self.ccce)

    def test_record_generation(self):
        """Test recording a generation."""
        state = {'phi': 0.78, 'lambda': 0.95, 'gamma': 0.08, 'xi': 1.0}
        record = self.tracker.record_generation(state)

        self.assertEqual(record.generation, 1)
        self.assertEqual(record.parent_hash, "GENESIS")
        self.assertEqual(len(record.state_hash), 16)

    def test_lineage_chain(self):
        """Test that lineage forms a proper hash chain."""
        state1 = {'phi': 0.78, 'lambda': 0.95, 'gamma': 0.08, 'xi': 1.0}
        state2 = {'phi': 0.79, 'lambda': 0.96, 'gamma': 0.07, 'xi': 1.1}

        record1 = self.tracker.record_generation(state1)
        record2 = self.tracker.record_generation(state2)

        # Second record should reference first
        self.assertEqual(record2.parent_hash, record1.state_hash)

    def test_lineage_verification(self):
        """Test lineage chain verification."""
        for i in range(5):
            state = {'phi': 0.78 + i*0.01, 'lambda': 0.95, 'gamma': 0.08, 'xi': 1.0}
            self.tracker.record_generation(state)

        self.assertTrue(self.tracker.verify_lineage())

    def test_get_generation(self):
        """Test getting current generation number."""
        self.assertEqual(self.tracker.get_generation(), 0)

        state = {'phi': 0.78, 'lambda': 0.95, 'gamma': 0.08, 'xi': 1.0}
        self.tracker.record_generation(state)

        self.assertEqual(self.tracker.get_generation(), 1)


class TestChronosSentinel(unittest.TestCase):
    """Test the complete CHRONOS sentinel."""

    def setUp(self):
        """Set up test fixtures."""
        self.chronos = ChronosSentinel()

    def test_initialization(self):
        """Test sentinel initialization."""
        self.assertEqual(self.chronos.VERSION, "1.0.0-LAMBDA_PHI")
        self.assertEqual(self.chronos.ORGANISM, "chronos_sentinel")
        self.assertEqual(self.chronos.AXIS, "temporal")

    def test_tick_operation(self):
        """Test the tick() action."""
        self.chronos.schedule_evolution()
        result = self.chronos.tick()

        self.assertIn('tau', result)
        self.assertIn('cycles_executed', result)

    def test_evolution_cycle_execution(self):
        """Test complete evolution cycle."""
        initial_gen = self.chronos.get_generation()

        # Schedule and execute
        self.chronos.schedule_evolution()
        self.chronos.tick()

        # Generation should have increased
        self.assertEqual(self.chronos.get_generation(), initial_gen + 1)

    def test_tau_progression(self):
        """Test that tau progresses with ticks."""
        initial_tau = self.chronos.get_tau()

        for _ in range(5):
            self.chronos.tick()

        self.assertGreater(self.chronos.get_tau(), initial_tau)

    def test_lineage_integrity(self):
        """Test lineage integrity over multiple cycles."""
        for _ in range(10):
            self.chronos.schedule_evolution()
            self.chronos.tick()

        self.assertTrue(self.chronos.verify_lineage())

    def test_metrics_consistency(self):
        """Test metrics stay within valid bounds."""
        for _ in range(20):
            self.chronos.schedule_evolution()
            self.chronos.tick()

        metrics = self.chronos.get_metrics()

        self.assertGreaterEqual(metrics['phi'], PHI_THRESHOLD)
        self.assertLessEqual(metrics['lambda'], 1.0)
        self.assertGreater(metrics['gamma'], 0)

    def test_coherence_lock_detection(self):
        """Test coherence lock detection."""
        # Force high coherence state
        self.chronos.ccce.phi = 0.85
        self.chronos.ccce.lambda_c = 0.98

        self.assertTrue(self.chronos.is_coherence_locked())


class TestTelemetryCapsule(unittest.TestCase):
    """Test telemetry capsule functionality."""

    def test_capsule_creation(self):
        """Test capsule factory method."""
        capsule = TelemetryCapsule.create(
            organism='test_organism',
            event='TEST_EVENT',
            phi=0.78,
            lambda_c=0.95,
            gamma=0.08,
            xi=1.0,
            chi=0.0,
            data={'key': 'value'}
        )

        self.assertEqual(capsule.organism, 'test_organism')
        self.assertEqual(capsule.event, 'TEST_EVENT')
        self.assertEqual(capsule.phi, 0.78)

    def test_checksum_computation(self):
        """Test checksum is computed correctly."""
        checksum = TelemetryCapsule.compute_checksum(0.78, 0.95, 0.08, 1.0, 0.0)
        self.assertEqual(len(checksum), 16)

    def test_json_serialization(self):
        """Test JSON serialization."""
        capsule = TelemetryCapsule.create(
            organism='test',
            event='TEST',
            phi=0.78,
            lambda_c=0.95,
            gamma=0.08,
            xi=1.0,
            data={}
        )

        json_str = capsule.to_json()
        self.assertIn('timestamp', json_str)
        self.assertIn('metrics', json_str)
        self.assertIn('checksum', json_str)


class TestThreadSafety(unittest.TestCase):
    """Test thread safety of CHRONOS sentinel."""

    def test_concurrent_ticks(self):
        """Test concurrent tick operations."""
        chronos = ChronosSentinel()
        errors = []

        def tick_many():
            try:
                for _ in range(10):
                    chronos.schedule_evolution()
                    chronos.tick()
            except Exception as e:
                errors.append(e)

        threads = [threading.Thread(target=tick_many) for _ in range(5)]

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(len(errors), 0)
        self.assertTrue(chronos.verify_lineage())


if __name__ == '__main__':
    unittest.main(verbosity=2)
