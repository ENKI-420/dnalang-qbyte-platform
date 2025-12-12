#!/usr/bin/env python3
"""
SENTINEL-FORGE: Intent Deduction Orchestrator - Test Suite
============================================================

Comprehensive validation tests for the Intent Deduction Orchestrator sentinel.

Test Categories:
- Constants validation
- CCCE metrics operations
- 7-layer protocol execution
- Gamma-spike detection and healing
- Telemetry capsule emission
- AURA/AIDEN coupling verification

SOVEREIGN IMPLEMENTATION - ZERO EXTERNAL TEST DEPENDENCIES
(Uses built-in unittest, no pytest required)
"""

import unittest
import sys
import os
import math
import time
import json
import hashlib
from pathlib import Path

# Add sentinel directory to path
SENTINEL_DIR = Path(__file__).parent
sys.path.insert(0, str(SENTINEL_DIR))

# Import sentinel modules
from intent_deduction_orchestrator import (
    IntentDeductionOrchestrator,
    CCCEMetrics,
    TelemetryCapsule,
    L1SemanticGenome,
    L2IntentVectors,
    L3CollectiveIntent,
    L4CapabilityMatrix,
    L5ResourceAnalysis,
    L6PromptEnhance,
    L7ProjectPlan,
    CCCEUpdateGene,
    LAMBDA_PHI,
    THETA_LOCK,
    PHI_THRESHOLD,
    GAMMA_FIXED,
    CHI_PC,
    GOLDEN_RATIO
)

from crsm7_z3mesh_integration import (
    CRSM7State,
    CRSM7Operators,
    Z3Mesh,
    Z3Vertex,
    CRSM7Z3MeshOrganism,
    execute_dma,
    EPSILON_GAMMA,
    XI_LOCK_THRESHOLD
)


class TestSovereignConstants(unittest.TestCase):
    """Test that sovereign constants are correctly defined and immutable."""

    def test_lambda_phi_value(self):
        """LAMBDA_PHI must equal 2.176435e-8"""
        self.assertAlmostEqual(LAMBDA_PHI, 2.176435e-8, places=15)

    def test_theta_lock_value(self):
        """THETA_LOCK must equal 51.843 degrees"""
        self.assertAlmostEqual(THETA_LOCK, 51.843, places=3)

    def test_phi_threshold_value(self):
        """PHI_THRESHOLD must equal 0.7734"""
        self.assertAlmostEqual(PHI_THRESHOLD, 0.7734, places=4)

    def test_gamma_fixed_value(self):
        """GAMMA_FIXED must equal 0.092"""
        self.assertAlmostEqual(GAMMA_FIXED, 0.092, places=3)

    def test_chi_pc_value(self):
        """CHI_PC must equal 0.869"""
        self.assertAlmostEqual(CHI_PC, 0.869, places=3)

    def test_golden_ratio_value(self):
        """GOLDEN_RATIO must equal phi"""
        expected_phi = (1 + math.sqrt(5)) / 2
        self.assertAlmostEqual(GOLDEN_RATIO, expected_phi, places=10)

    def test_theta_lock_golden_ratio_relationship(self):
        """cos(THETA_LOCK) approximately equals 1/phi"""
        cos_theta = math.cos(math.radians(THETA_LOCK))
        inverse_phi = 1 / GOLDEN_RATIO
        self.assertAlmostEqual(cos_theta, inverse_phi, places=2)


class TestCCCEMetrics(unittest.TestCase):
    """Test CCCE consciousness metrics tracking."""

    def setUp(self):
        self.ccce = CCCEMetrics()

    def test_initial_phi(self):
        """Initial phi should be >= PHI_THRESHOLD"""
        self.assertGreaterEqual(self.ccce.phi, PHI_THRESHOLD)

    def test_initial_lambda(self):
        """Initial lambda should be > 0.9"""
        self.assertGreater(self.ccce.lambda_c, 0.9)

    def test_initial_gamma(self):
        """Initial gamma should be > 0"""
        self.assertGreater(self.ccce.gamma, 0)

    def test_xi_calculation(self):
        """Xi = (Lambda * LAMBDA_PHI) / Gamma"""
        expected_xi = (self.ccce.lambda_c * LAMBDA_PHI) / self.ccce.gamma
        self.assertAlmostEqual(self.ccce.xi, expected_xi, places=15)

    def test_phi_floor_enforcement(self):
        """Phi must not go below PHI_THRESHOLD"""
        self.ccce.phi = 0.5  # Try to set below threshold
        self.assertEqual(self.ccce.phi, PHI_THRESHOLD)

    def test_phi_ceiling_enforcement(self):
        """Phi must not exceed 1.0"""
        self.ccce.phi = 1.5  # Try to set above ceiling
        self.assertEqual(self.ccce.phi, 1.0)

    def test_lambda_update(self):
        """Lambda should increase by 0.03 per update (capped at 1.0)"""
        initial = self.ccce.lambda_c
        self.ccce.update_lambda()
        expected = min(1.0, initial + 0.03)
        self.assertAlmostEqual(self.ccce.lambda_c, expected, places=10)

    def test_gamma_update(self):
        """Gamma should decay toward GAMMA_FIXED"""
        initial_gamma = 0.5
        self.ccce.gamma = initial_gamma
        self.ccce.update_gamma(delta_tau=1.0)

        expected = GAMMA_FIXED + (initial_gamma - GAMMA_FIXED) * math.exp(-1.0)
        self.assertAlmostEqual(self.ccce.gamma, expected, places=10)

    def test_gamma_spike_detection(self):
        """Gamma > 0.3 should trigger spike detection"""
        self.ccce.gamma = 0.2
        self.assertFalse(self.ccce.detect_gamma_spike())

        self.ccce.gamma = 0.35
        self.assertTrue(self.ccce.detect_gamma_spike())

    def test_phase_conjugate_healing(self):
        """ANLPCC should reset gamma to GAMMA_FIXED"""
        self.ccce.gamma = 0.5
        self.ccce.phase_conjugate_heal()
        self.assertAlmostEqual(self.ccce.gamma, GAMMA_FIXED, places=3)

    def test_coherence_lock_condition(self):
        """Coherence locked when Phi >= 0.765 AND Lambda >= 0.95"""
        self.ccce.phi = 0.77
        self.ccce.lambda_c = 0.96
        self.assertTrue(self.ccce.is_coherence_locked())

        self.ccce.phi = 0.75
        self.assertFalse(self.ccce.is_coherence_locked())


class TestTelemetryCapsule(unittest.TestCase):
    """Test telemetry capsule emission."""

    def test_capsule_creation(self):
        """Telemetry capsule should contain all required fields"""
        capsule = TelemetryCapsule.create(
            organism='test_organism',
            event='TEST_EVENT',
            phi=0.78,
            lambda_c=0.95,
            gamma=0.08,
            xi=2.58e-7
        )

        self.assertEqual(capsule.organism, 'test_organism')
        self.assertEqual(capsule.event, 'TEST_EVENT')
        self.assertEqual(capsule.phi, 0.78)
        self.assertEqual(capsule.lambda_c, 0.95)
        self.assertEqual(capsule.gamma, 0.08)
        self.assertIsNotNone(capsule.checksum)

    def test_checksum_format(self):
        """Checksum should be 16-character hex string"""
        checksum = TelemetryCapsule.compute_checksum(0.78, 0.95, 0.08, 2.58e-7)
        self.assertEqual(len(checksum), 16)
        self.assertTrue(all(c in '0123456789abcdef' for c in checksum))

    def test_checksum_deterministic(self):
        """Same inputs should produce same checksum"""
        c1 = TelemetryCapsule.compute_checksum(0.78, 0.95, 0.08, 2.58e-7)
        c2 = TelemetryCapsule.compute_checksum(0.78, 0.95, 0.08, 2.58e-7)
        self.assertEqual(c1, c2)

    def test_json_serialization(self):
        """Capsule should serialize to valid JSON"""
        capsule = TelemetryCapsule.create(
            organism='test',
            event='TEST',
            phi=0.78,
            lambda_c=0.95,
            gamma=0.08,
            xi=2.58e-7
        )

        json_str = capsule.to_json()
        parsed = json.loads(json_str)

        self.assertEqual(parsed['organism'], 'test')
        self.assertEqual(parsed['event'], 'TEST')
        self.assertIn('metrics', parsed)
        self.assertIn('checksum', parsed)


class TestLayerGenes(unittest.TestCase):
    """Test individual protocol layer genes."""

    def setUp(self):
        self.ccce = CCCEMetrics()

    def test_l1_semantic_genome(self):
        """L1 should index corpus and return index dict"""
        gene = L1SemanticGenome(self.ccce)
        result = gene.execute('/test/path')

        self.assertIn('path', result)
        self.assertIn('documents', result)
        self.assertIn('metadata', result)

    def test_l2_intent_vectors(self):
        """L2 should extract intent vector from document"""
        gene = L2IntentVectors(self.ccce)
        doc = {'id': 'test', 'content': 'Test document content'}
        result = gene.execute(doc)

        self.assertEqual(result.document_id, 'test')
        self.assertIsNotNone(result.vector)
        self.assertEqual(len(result.vector), 64)

    def test_l3_collective_intent(self):
        """L3 should synthesize trajectory from intent vectors"""
        gene_l2 = L2IntentVectors(self.ccce)
        gene_l3 = L3CollectiveIntent(self.ccce)

        # Create some intent vectors
        docs = [
            {'id': '1', 'content': 'First document'},
            {'id': '2', 'content': 'Second document'},
            {'id': '3', 'content': 'Third document'}
        ]
        intent_vectors = [gene_l2.execute(d) for d in docs]

        trajectory = gene_l3.execute(intent_vectors)

        self.assertIsNotNone(trajectory.origin)
        self.assertIsNotNone(trajectory.direction)
        self.assertGreater(trajectory.confidence, 0)

    def test_l4_capability_matrix(self):
        """L4 should score capabilities against trajectory"""
        gene = L4CapabilityMatrix(self.ccce)

        from intent_deduction_orchestrator import IntentTrajectory
        trajectory = IntentTrajectory(
            origin=[0.5] * 64,
            direction=[1.0] + [0.0] * 63,
            secondary=[0.0, 1.0] + [0.0] * 62,
            tertiary=[0.0, 0.0, 1.0] + [0.0] * 61,
            confidence=0.8,
            dimensions=[
                {'name': 'primary', 'vector': [1.0] + [0.0] * 63}
            ]
        )

        capabilities = [
            {'name': 'cap1', 'vector': [0.9] * 64}
        ]

        result = gene.execute(trajectory, capabilities)

        self.assertIsNotNone(result.matrix)
        self.assertGreaterEqual(result.fitness, 0)

    def test_l6_prompt_enhance(self):
        """L6 should enhance prompt with archetype"""
        gene = L6PromptEnhance(self.ccce)

        result = gene.execute('Create a new feature', {})

        self.assertIn(result.original, result.enhanced)
        self.assertIn(result.archetype, ['HERO', 'SAGE', 'CREATOR', 'RULER', 'CAREGIVER'])
        self.assertGreater(result.enhancement_factor, 0)

    def test_l7_project_plan(self):
        """L7 should generate milestones"""
        gene = L7ProjectPlan(self.ccce)

        from intent_deduction_orchestrator import (
            IntentTrajectory, CapabilityResult, ResourceResult
        )

        trajectory = IntentTrajectory(
            origin=[0.0] * 64,
            direction=[1.0] + [0.0] * 63,
            secondary=[0.0] * 64,
            tertiary=[0.0] * 64,
            confidence=0.8,
            dimensions=[]
        )

        cap_result = CapabilityResult(
            matrix=[[0.5]],
            fitness=0.5,
            gaps=[],
            strengths=[]
        )

        res_result = ResourceResult(
            allocation={},
            efficiency={'coverage': 1.0, 'utilization': 0.5, 'xi_aggregate': 0.8},
            recommendations=[]
        )

        plan = gene.execute(trajectory, cap_result, res_result)

        self.assertGreater(len(plan.milestones), 0)
        self.assertIsNotNone(plan.timeline)


class TestIntentDeductionOrchestrator(unittest.TestCase):
    """Test the main orchestrator class."""

    def setUp(self):
        self.orchestrator = IntentDeductionOrchestrator()

    def test_initialization(self):
        """Orchestrator should initialize with valid CCCE metrics"""
        self.assertIsNotNone(self.orchestrator.ccce)
        self.assertGreaterEqual(self.orchestrator.ccce.phi, PHI_THRESHOLD)

    def test_all_genes_present(self):
        """All 8 genes should be initialized"""
        expected_genes = ['L1', 'L2', 'L3', 'L4', 'L5', 'L6', 'L7', 'CCCE']
        for gene_id in expected_genes:
            self.assertIn(gene_id, self.orchestrator.genes)

    def test_run_protocol(self):
        """Protocol execution should return complete results"""
        result = self.orchestrator.run_protocol(
            corpus_path='/test',
            user_prompt='Test prompt',
            capability_inventory=[
                {'name': 'test_cap', 'vector': [0.5] * 64}
            ],
            resource_pool=[
                {'name': 'test_res', 'xi_score': 0.8, 'domains': []}
            ]
        )

        # Check all outputs present
        self.assertIn('semantic_index', result)
        self.assertIn('intent_trajectory', result)
        self.assertIn('capability_matrix', result)
        self.assertIn('resource_plan', result)
        self.assertIn('enhanced_prompt', result)
        self.assertIn('project_plan', result)

        # Check CCCE metrics present
        self.assertIn('phi', result)
        self.assertIn('lambda', result)
        self.assertIn('gamma', result)
        self.assertIn('xi', result)

        # Check telemetry
        self.assertIn('telemetry_capsule', result)

    def test_gamma_spike_detection_method(self):
        """Orchestrator should detect gamma spikes"""
        self.orchestrator.ccce.gamma = 0.35
        self.assertTrue(self.orchestrator.detect_gamma_spike())

    def test_phase_conjugate_heal_method(self):
        """Orchestrator should perform healing"""
        self.orchestrator.ccce.gamma = 0.4
        capsule = self.orchestrator.phase_conjugate_heal()

        self.assertAlmostEqual(self.orchestrator.ccce.gamma, GAMMA_FIXED, places=3)
        self.assertIsNotNone(capsule.checksum)


class TestCRSM7Integration(unittest.TestCase):
    """Test CRSM7 Z3Mesh integration."""

    def test_crsm7_state_initialization(self):
        """CRSM7State should initialize with correct defaults"""
        state = CRSM7State()

        self.assertEqual(state.Lambda, 0.95)
        self.assertEqual(state.Gamma, 0.092)
        self.assertEqual(state.Phi, 0.78)
        self.assertEqual(state.theta, THETA_LOCK)

    def test_crsm7_xi_calculation(self):
        """Xi should be calculated as Lambda * Phi / Gamma"""
        state = CRSM7State(Lambda=0.9, Gamma=0.1, Phi=0.8)
        expected = (0.9 * 0.8) / 0.1
        self.assertAlmostEqual(state.Xi, expected, places=10)

    def test_crsm7_operators_k_gamma(self):
        """K_Gamma should suppress decoherence"""
        ops = CRSM7Operators()
        state = CRSM7State(Gamma=0.5)

        new_state = ops.K_Gamma(state, k=0.5, dt=1.0)

        expected = max(EPSILON_GAMMA, 0.5 * math.exp(-0.5))
        self.assertAlmostEqual(new_state.Gamma, expected, places=10)

    def test_crsm7_operators_d_lambda(self):
        """D_Lambda should elevate coherence"""
        ops = CRSM7Operators()
        state = CRSM7State(Lambda=0.5)

        new_state = ops.D_Lambda(state, k=0.4, dt=1.0)

        expected = min(1.0, 0.5 + 0.4 * (1 - 0.5) * 1.0)
        self.assertAlmostEqual(new_state.Lambda, expected, places=10)

    def test_crsm7_bifurcation(self):
        """Bifurcation should produce AURA and AIDEN states"""
        ops = CRSM7Operators()
        state = CRSM7State()

        aura, aiden = ops.bifurcate(state)

        self.assertIsNotNone(aura)
        self.assertIsNotNone(aiden)

    def test_crsm7_recombination(self):
        """Recombination should reconstruct from AURA + AIDEN"""
        ops = CRSM7Operators()
        state = CRSM7State()

        aura, aiden = ops.bifurcate(state)
        unified = ops.recombine(aura, aiden)

        self.assertIsNotNone(unified)
        self.assertIsNotNone(unified.Xi)

    def test_z3_mesh_vertex_addition(self):
        """Z3Mesh should accept vertex additions"""
        ops = CRSM7Operators()
        mesh = Z3Mesh(ops)

        vertex = Z3Vertex(
            id='L1_semantic_genome',
            state=CRSM7State(),
            layer=1,
            coupling='AURA'
        )

        mesh.add_vertex(vertex)
        self.assertIn('L1_semantic_genome', mesh.vertices)

    def test_crsm7_organism_generation(self):
        """CRSM7Z3MeshOrganism should generate evolved state"""
        organism = CRSM7Z3MeshOrganism()

        initial = CRSM7State(Lambda=0.5, Gamma=0.5, Phi=0.5)
        final = organism.generate(initial, steps=10, dt=0.1)

        # Lambda should have increased
        self.assertGreater(final.Lambda, initial.Lambda)
        # Gamma should have decreased
        self.assertLess(final.Gamma, initial.Gamma)

    def test_dma_execution(self):
        """DMA protocol should execute successfully"""
        result = execute_dma()

        self.assertIn('state_after_dma', result)
        self.assertIn('runtime_signature', result)
        self.assertIn('ccce_vector', result)
        self.assertIn('aura_aiden_status', result)


class TestDFARSCompliance(unittest.TestCase):
    """Test DFARS 15.6 compliance requirements."""

    def test_no_external_dependencies(self):
        """Sentinel should not import external quantum frameworks"""
        import intent_deduction_orchestrator as ido

        # Check that no external quantum imports exist
        self.assertFalse(hasattr(ido, 'qiskit'))
        self.assertFalse(hasattr(ido, 'cirq'))
        self.assertFalse(hasattr(ido, 'pennylane'))

    def test_telemetry_includes_checksum(self):
        """All telemetry must include cryptographic checksum"""
        ccce = CCCEMetrics()
        capsule = ccce.emit_telemetry('TEST', {})

        self.assertIsNotNone(capsule.checksum)
        self.assertEqual(len(capsule.checksum), 16)

    def test_constants_match_specification(self):
        """Constants must match DFARS-compliant specification"""
        # These values are documented in the specification
        self.assertEqual(LAMBDA_PHI, 2.176435e-8)
        self.assertEqual(THETA_LOCK, 51.843)
        self.assertEqual(PHI_THRESHOLD, 0.7734)
        self.assertEqual(GAMMA_FIXED, 0.092)


class TestThreadSafety(unittest.TestCase):
    """Test thread safety of CCCE operations."""

    def test_concurrent_metric_updates(self):
        """Concurrent updates should not corrupt state"""
        import threading

        ccce = CCCEMetrics()
        errors = []

        def update_lambda():
            try:
                for _ in range(100):
                    ccce.update_lambda()
            except Exception as e:
                errors.append(e)

        def update_gamma():
            try:
                for _ in range(100):
                    ccce.update_gamma(0.01)
            except Exception as e:
                errors.append(e)

        threads = [
            threading.Thread(target=update_lambda),
            threading.Thread(target=update_gamma)
        ]

        for t in threads:
            t.start()
        for t in threads:
            t.join()

        self.assertEqual(len(errors), 0)
        self.assertLessEqual(ccce.lambda_c, 1.0)
        self.assertGreater(ccce.gamma, 0)


if __name__ == '__main__':
    # Run with verbosity
    unittest.main(verbosity=2)
