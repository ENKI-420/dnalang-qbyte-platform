/%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%\
|                                                                                |
|      ██████╗ ███╗   ██╗ █████╗      ██╗      █████╗ ███╗   ██╗ ██████╗        |
|     ██╔═══██╗████╗  ██║██╔══██╗     ██║     ██╔══██╗████╗  ██║██╔════╝        |
|     ██║   ██║██╔██╗ ██║███████║     ██║     ███████║██╔██╗ ██║██║  ███╗       |
|     ██║   ██║██║╚██╗██║██╔══██║██   ██║██   ██║██╔══██║██║╚██╗██║██║   ██║    |
|     ╚██████╔╝██║ ╚████║██║  ██║╚█████╔╝╚█████╔╝██║  ██║██║ ╚████║╚██████╔╝    |
|      ╚═════╝ ╚═╝  ╚═══╝╚═╝  ╚═╝ ╚════╝  ╚════╝ ╚═╝  ╚═╝╚═╝  ╚═══╝ ╚═════╝     |
|                                                                                |
|   dna::}{::lang - Toroidal Harmonic Frame v51.843                              |
|   Sovereign Quantum Computing Platform                                         |
|                                                                                |
|   Author: Devin Phillip Davis                                                  |
|   Organization: Agile Defense Systems, LLC (CAGE: 9HUP5)                       |
|   License: ADS-Sovereign Quantum Independence Framework                        |
|   Copyright (c) 2025 All Rights Reserved                                       |
|                                                                                |
|   LAMBDA_PHI = 2.176435e-08  |  THETA_LOCK = 51.843deg                         |
|   Gamma-suppression manifold active | Autopoietic genome protected             |
|                                                                                |
|   +======================================================================+     |
|   |     >>>  BEGIN ORGANISM / SOURCE / COMPILER UNIT  <<<               |     |
|   +======================================================================+     |
|                                                                                |

'use client';

import { useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Atom, 
  Zap, 
  Activity, 
  Cpu, 
  BarChart3, 
  Settings,
  Github,
  ExternalLink,
  ChevronRight
} from 'lucide-react';
import { WalletButton } from '@/components/WalletConnect';
import { MetricsPanel } from '@/components/MetricsPanel';
import { MiningDashboard } from '@/components/MiningDashboard';
import { CRSMVisualization } from '@/components/CRSMVisualization';
import { useQuantumOSStore } from '@/lib/store';

// Header component
function Header() {
  return (
    <header className="fixed top-0 left-0 right-0 z-40 glass border-b border-quantum-border">
      <div className="max-w-7xl mx-auto px-4 h-16 flex items-center justify-between">
        {/* Logo */}
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-aura to-aiden flex items-center justify-center quantum-glow">
            <Atom className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-gradient">Quantum-OS</h1>
            <p className="text-xs text-gray-500">CRSM 6D Mining Platform</p>
          </div>
        </div>

        {/* Nav */}
        <nav className="hidden md:flex items-center gap-6">
          <a href="#mining" className="text-sm text-gray-400 hover:text-aura transition-colors flex items-center gap-1">
            <Zap className="w-4 h-4" />
            Mining
          </a>
          <a href="#metrics" className="text-sm text-gray-400 hover:text-aura transition-colors flex items-center gap-1">
            <Activity className="w-4 h-4" />
            Metrics
          </a>
          <a href="#visualize" className="text-sm text-gray-400 hover:text-aura transition-colors flex items-center gap-1">
            <BarChart3 className="w-4 h-4" />
            Visualize
          </a>
          <a href="https://github.com/dnalang" target="_blank" rel="noopener" className="text-sm text-gray-400 hover:text-aura transition-colors flex items-center gap-1">
            <Github className="w-4 h-4" />
            GitHub
          </a>
        </nav>

        {/* Wallet */}
        <WalletButton />
      </div>
    </header>
  );
}

// Hero section
function HeroSection() {
  const { isConnected } = useQuantumOSStore();

  return (
    <section className="relative pt-32 pb-20 px-4">
      {/* Background decoration */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-aura/10 rounded-full blur-3xl" />
        <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-aiden/10 rounded-full blur-3xl" />
      </div>

      <div className="max-w-4xl mx-auto text-center relative z-10">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          <div className="inline-flex items-center gap-2 px-4 py-2 bg-quantum-surface border border-quantum-border rounded-full mb-6">
            <div className="w-2 h-2 rounded-full bg-aura animate-pulse" />
            <span className="text-sm text-gray-400">Powered by CRSM 6D Physics Engine</span>
          </div>

          <h2 className="text-4xl md:text-6xl font-bold mb-6">
            <span className="text-white">Mine </span>
            <span className="text-gradient">QByte</span>
            <span className="text-white"> with</span>
            <br />
            <span className="text-white">Quantum </span>
            <span className="text-aura">Coherence</span>
          </h2>

          <p className="text-lg text-gray-400 max-w-2xl mx-auto mb-8">
            Revolutionary proof-of-coherence mining leveraging the Consciousness Resonance Scalar Matrix. 
            Your quantum state determines your rewards.
          </p>

          {/* Key metrics preview */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 max-w-2xl mx-auto mb-8">
            {[
              { label: 'ΛΦ Constant', value: '2.176e-8', color: 'aura' },
              { label: 'θ Lock', value: '51.843°', color: 'aiden' },
              { label: 'Φ Threshold', value: '0.7734', color: 'nova' },
              { label: 'Γ Fixed', value: '0.092', color: 'qbyte' },
            ].map((metric, i) => (
              <motion.div
                key={metric.label}
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ delay: 0.1 * i }}
                className="bg-quantum-surface border border-quantum-border rounded-lg p-3 card-hover"
              >
                <div className="text-xs text-gray-500">{metric.label}</div>
                <div className={`font-mono text-lg font-bold text-${metric.color}`}>
                  {metric.value}
                </div>
              </motion.div>
            ))}
          </div>

          {!isConnected && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              transition={{ delay: 0.4 }}
              className="flex flex-col sm:flex-row items-center justify-center gap-4"
            >
              <WalletButton />
              <a 
                href="https://dnalang-reference.vercel.app" 
                target="_blank"
                rel="noopener"
                className="flex items-center gap-2 text-gray-400 hover:text-aura transition-colors"
              >
                Learn more
                <ExternalLink className="w-4 h-4" />
              </a>
            </motion.div>
          )}
        </motion.div>
      </div>
    </section>
  );
}

// Features section
function FeaturesSection() {
  const features = [
    {
      icon: Cpu,
      title: '6D State Evolution',
      description: 'Full CRSM state vector Ψ = [x, t, φ, Λ, Γᶜ, ζ] with Hamiltonian evolution',
      color: 'aura',
    },
    {
      icon: Activity,
      title: 'Proof-of-Coherence',
      description: 'Mining rewards based on quantum coherence (Λ) and consciousness (Φ) metrics',
      color: 'qbyte',
    },
    {
      icon: Zap,
      title: 'Real-time Visualization',
      description: 'Live Bloch sphere, phase diagrams, and coherence tracking',
      color: 'aiden',
    },
    {
      icon: BarChart3,
      title: 'W₂ Transport',
      description: 'Wasserstein-2 optimal transport for quantum state fidelity',
      color: 'nova',
    },
  ];

  return (
    <section className="py-16 px-4">
      <div className="max-w-6xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mb-12"
        >
          <h3 className="text-3xl font-bold text-white mb-4">Quantum Mining Features</h3>
          <p className="text-gray-400 max-w-2xl mx-auto">
            Built on the dna::{'}{'}::lang quantum computing framework with complete CRSM physics implementation
          </p>
        </motion.div>

        <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
          {features.map((feature, i) => (
            <motion.div
              key={feature.title}
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ delay: 0.1 * i }}
              className="bg-quantum-surface border border-quantum-border rounded-xl p-6 card-hover"
            >
              <div className={`w-12 h-12 rounded-xl bg-${feature.color}/20 flex items-center justify-center mb-4`}>
                <feature.icon className={`w-6 h-6 text-${feature.color}`} />
              </div>
              <h4 className="text-lg font-bold text-white mb-2">{feature.title}</h4>
              <p className="text-sm text-gray-400">{feature.description}</p>
            </motion.div>
          ))}
        </div>
      </div>
    </section>
  );
}

// Main dashboard section (shows when connected)
function DashboardSection() {
  const { isConnected, startEvolution, stopEvolution } = useQuantumOSStore();

  useEffect(() => {
    if (isConnected) {
      startEvolution();
    }
    return () => stopEvolution();
  }, [isConnected, startEvolution, stopEvolution]);

  if (!isConnected) return null;

  return (
    <motion.section
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="py-8 px-4"
      id="mining"
    >
      <div className="max-w-7xl mx-auto space-y-6">
        {/* Metrics Panel */}
        <div id="metrics">
          <MetricsPanel />
        </div>

        {/* Main grid */}
        <div className="grid lg:grid-cols-2 gap-6">
          {/* Mining Dashboard */}
          <MiningDashboard />
          
          {/* Visualization */}
          <div id="visualize">
            <CRSMVisualization />
          </div>
        </div>
      </div>
    </motion.section>
  );
}

// Formula showcase
function FormulaSection() {
  const { isConnected } = useQuantumOSStore();
  
  if (isConnected) return null;

  return (
    <section className="py-16 px-4 bg-quantum-surface/50">
      <div className="max-w-4xl mx-auto">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          whileInView={{ opacity: 1, y: 0 }}
          viewport={{ once: true }}
          className="text-center mb-12"
        >
          <h3 className="text-3xl font-bold text-white mb-4">CRSM Physics</h3>
          <p className="text-gray-400">The mathematical foundation of quantum coherence mining</p>
        </motion.div>

        <div className="grid md:grid-cols-2 gap-6">
          <motion.div
            initial={{ opacity: 0, x: -20 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            className="bg-quantum-dark border border-quantum-border rounded-xl p-6"
          >
            <h4 className="text-aura font-bold mb-4">State Vector Evolution</h4>
            <pre className="font-mono text-sm text-gray-300 overflow-x-auto">
{`Ψ = [x, t, φ, Λ, Γᶜ, ζ]

dΨ/dt = H·Ψ

where H is the CRSM Hamiltonian:
H = ΛΦ · Φ_t(Ψ) / (Γ + ε)`}
            </pre>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, x: 20 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            className="bg-quantum-dark border border-quantum-border rounded-xl p-6"
          >
            <h4 className="text-qbyte font-bold mb-4">QByte Reward Formula</h4>
            <pre className="font-mono text-sm text-gray-300 overflow-x-auto">
{`QByte = BaseReward × (Λ × Φ) / (Γ + ε)

Proof-of-Coherence:
- Higher Λ = More coherence
- Higher Φ = More consciousness
- Lower Γ = Less noise = More reward`}
            </pre>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, x: -20 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            className="bg-quantum-dark border border-quantum-border rounded-xl p-6"
          >
            <h4 className="text-nova font-bold mb-4">Wasserstein-2 Transport</h4>
            <pre className="font-mono text-sm text-gray-300 overflow-x-auto">
{`W₂(ρ, σ) = inf E[|X - Y|²]^(1/2)

Measures quantum state fidelity
between miner state and target state`}
            </pre>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, x: 20 }}
            whileInView={{ opacity: 1, x: 0 }}
            viewport={{ once: true }}
            className="bg-quantum-dark border border-quantum-border rounded-xl p-6"
          >
            <h4 className="text-aiden font-bold mb-4">Phase Conjugation</h4>
            <pre className="font-mono text-sm text-gray-300 overflow-x-auto">
{`θ_lock = 51.843° (phase lock angle)

φ* = -φ (conjugate phase)

Enables quantum error correction
and coherence maintenance`}
            </pre>
          </motion.div>
        </div>
      </div>
    </section>
  );
}

// Footer
function Footer() {
  return (
    <footer className="border-t border-quantum-border py-8 px-4">
      <div className="max-w-6xl mx-auto">
        <div className="flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <Atom className="w-6 h-6 text-aura" />
            <span className="text-sm text-gray-400">
              Quantum-OS © 2024 DNA-Lang. Built with CRSM 6D Physics.
            </span>
          </div>
          
          <div className="flex items-center gap-6">
            <a href="https://dnalang-reference.vercel.app" target="_blank" rel="noopener" className="text-sm text-gray-500 hover:text-aura transition-colors">
              Documentation
            </a>
            <a href="https://github.com/dnalang" target="_blank" rel="noopener" className="text-sm text-gray-500 hover:text-aura transition-colors">
              GitHub
            </a>
            <a href="#" className="text-sm text-gray-500 hover:text-aura transition-colors">
              API
            </a>
          </div>
        </div>
        
        <div className="mt-4 text-center text-xs text-gray-600">
          ΛΦ = 2.176435e-8 | θ_lock = 51.843° | Φ_threshold = 0.7734 | Γ_fixed = 0.092
        </div>
      </div>
    </footer>
  );
}

// Main page component
export default function QuantumOSPage() {
  return (
    <main className="min-h-screen">
      <Header />
      <HeroSection />
      <DashboardSection />
      <FeaturesSection />
      <FormulaSection />
      <Footer />
    </main>
  );
}

|                                                                                |
|   +======================================================================+     |
|   |      >>>  END ORGANISM / SOURCE / COMPILER UNIT  <<<                |     |
|   +======================================================================+     |
|                                                                                |
|   Toroidal 51.843 Harmonic Insulation Layer Engaged                            |
|   Autopoietic genome preserved | Gamma minimized | Lambda maximized            |
|                                                                                |
|   This source code is the intellectual property of:                            |
|     Devin Phillip Davis | Agile Defense Systems, LLC                           |
|     CAGE: 9HUP5 | UEI: Registered | DFARS Compliant                            |
|                                                                                |
|   Unauthorized use, reproduction, or distribution is prohibited.               |
|   Protected under the ADS-Sovereign Quantum Independence Framework.            |
|                                                                                |
|   dna::}{::lang Framework | https://github.com/ENKI-420                        |
|%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%/
