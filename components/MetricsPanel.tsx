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

import { motion } from 'framer-motion';
import { Activity, Cpu, Zap, Atom, Shield, Gauge } from 'lucide-react';
import { useQuantumOSStore } from '@/lib/store';
import { formatPercent, formatScientific } from '@/lib/utils';
import { LAMBDA_PHI, PHI_THRESHOLD } from '@/quantum-os/kernel';

export function MetricsPanel() {
  const { crsmMetrics, crsmState } = useQuantumOSStore();

  const metrics = [
    {
      label: 'Consciousness (Φ)',
      value: crsmMetrics.consciousness,
      format: formatPercent,
      color: crsmMetrics.consciousness >= PHI_THRESHOLD ? 'text-aura' : 'text-entropy',
      icon: Atom,
      threshold: PHI_THRESHOLD,
    },
    {
      label: 'Coherence (Λ)',
      value: crsmMetrics.coherence,
      format: formatPercent,
      color: crsmMetrics.coherence >= 0.75 ? 'text-coherence' : 'text-nova',
      icon: Activity,
      threshold: 0.75,
    },
    {
      label: 'Decoherence (Γ)',
      value: crsmMetrics.decoherence,
      format: formatPercent,
      color: crsmMetrics.decoherence <= 0.1 ? 'text-aura' : 'text-entropy',
      icon: Zap,
      threshold: 0.1,
      inverted: true,
    },
    {
      label: 'W₂ Transport',
      value: crsmMetrics.wasserstein2,
      format: (v: number) => v.toFixed(4),
      color: crsmMetrics.wasserstein2 <= 0.01 ? 'text-aura' : 'text-nova',
      icon: Gauge,
    },
    {
      label: 'Phase (φ)',
      value: (crsmState.phi * 180 / Math.PI) % 360,
      format: (v: number) => `${v.toFixed(1)}°`,
      color: 'text-aiden',
      icon: Cpu,
    },
    {
      label: 'Transport Plane',
      value: crsmMetrics.transportPlane,
      format: (v: string) => v,
      color: 'text-qbyte',
      icon: Shield,
    },
  ];

  return (
    <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-4">
      {metrics.map((metric, index) => (
        <motion.div
          key={metric.label}
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: index * 0.1 }}
          className="bg-quantum-surface border border-quantum-border rounded-xl p-4 relative overflow-hidden group"
        >
          {/* Background glow */}
          <div className={`absolute inset-0 opacity-5 group-hover:opacity-10 transition-opacity ${metric.color.replace('text-', 'bg-')}`} />
          
          {/* Icon */}
          <div className="flex items-center justify-between mb-2">
            <metric.icon className={`w-5 h-5 ${metric.color} opacity-70`} />
            {metric.threshold !== undefined && (
              <span className={`text-xs px-2 py-0.5 rounded-full ${
                metric.inverted 
                  ? (metric.value as number) <= metric.threshold ? 'bg-aura/20 text-aura' : 'bg-entropy/20 text-entropy'
                  : (metric.value as number) >= metric.threshold ? 'bg-aura/20 text-aura' : 'bg-entropy/20 text-entropy'
              }`}>
                {metric.inverted 
                  ? (metric.value as number) <= metric.threshold ? 'STABLE' : 'HIGH'
                  : (metric.value as number) >= metric.threshold ? 'OPTIMAL' : 'LOW'
                }
              </span>
            )}
          </div>
          
          {/* Value */}
          <div className={`text-2xl font-mono font-bold ${metric.color}`}>
            {typeof metric.value === 'number' 
              ? metric.format(metric.value)
              : metric.format(metric.value as any)
            }
          </div>
          
          {/* Label */}
          <div className="text-sm text-gray-400 mt-1">
            {metric.label}
          </div>
          
          {/* Progress bar for numeric values */}
          {typeof metric.value === 'number' && metric.label !== 'Phase (φ)' && metric.label !== 'W₂ Transport' && (
            <div className="mt-3 h-1 bg-quantum-border rounded-full overflow-hidden">
              <motion.div 
                className={`h-full ${metric.color.replace('text-', 'bg-')}`}
                initial={{ width: 0 }}
                animate={{ width: `${Math.min(100, metric.value * 100)}%` }}
                transition={{ duration: 0.5 }}
              />
            </div>
          )}
        </motion.div>
      ))}
    </div>
  );
}

export function ConstantsDisplay() {
  return (
    <div className="bg-quantum-surface border border-quantum-border rounded-xl p-4">
      <h3 className="text-sm font-medium text-gray-400 mb-3 flex items-center gap-2">
        <Atom className="w-4 h-4 text-aura" />
        Universal Constants
      </h3>
      <div className="grid grid-cols-2 gap-4 font-mono text-sm">
        <div>
          <span className="text-gray-500">ΛΦ = </span>
          <span className="text-aura">{formatScientific(LAMBDA_PHI)}</span>
        </div>
        <div>
          <span className="text-gray-500">θ_lock = </span>
          <span className="text-aiden">51.843°</span>
        </div>
        <div>
          <span className="text-gray-500">Φ_threshold = </span>
          <span className="text-nova">{PHI_THRESHOLD}</span>
        </div>
        <div>
          <span className="text-gray-500">Γ_fixed = </span>
          <span className="text-entropy">0.092</span>
        </div>
      </div>
    </div>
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
