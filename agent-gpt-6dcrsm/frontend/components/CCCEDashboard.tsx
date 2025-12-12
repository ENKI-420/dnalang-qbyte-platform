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

'use client'

import { motion } from 'framer-motion'

interface CCCEState {
  lambda: number
  gamma: number
  phi: number
  xi: number
}

interface CCCEDashboardProps {
  ccce: CCCEState
}

const MetricGauge = ({
  label,
  symbol,
  value,
  max,
  color,
  unit = '',
  warning = false,
}: {
  label: string
  symbol: string
  value: number
  max: number
  color: string
  unit?: string
  warning?: boolean
}) => {
  const percentage = Math.min(100, (value / max) * 100)

  return (
    <div className="relative">
      <div className="flex justify-between items-baseline mb-1">
        <span className="text-white/60 text-sm">{label}</span>
        <span
          className={`font-mono text-lg ${warning ? 'text-gamma animate-pulse' : ''}`}
          style={{ color: warning ? undefined : color }}
        >
          {symbol}={typeof value === 'number' ? value.toFixed(4) : value}{unit}
        </span>
      </div>
      <div className="h-2 bg-white/10 rounded-full overflow-hidden">
        <motion.div
          className="h-full rounded-full"
          style={{ backgroundColor: color }}
          initial={{ width: 0 }}
          animate={{ width: `${percentage}%` }}
          transition={{ duration: 0.5 }}
        />
      </div>
    </div>
  )
}

export function CCCEDashboard({ ccce }: CCCEDashboardProps) {
  const isSovereign = ccce.xi >= 8.0
  const needsHealing = ccce.gamma > 0.2

  return (
    <div className="bg-black/50 border border-white/10 rounded-lg p-4 space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="font-bold text-lg">CCCE Metrics</h2>
        {isSovereign && (
          <span className="px-2 py-1 text-xs bg-xi/20 text-xi rounded-full">
            SOVEREIGN
          </span>
        )}
      </div>

      {/* Central Xi Display */}
      <div className="relative flex items-center justify-center py-4">
        <div
          className={`w-24 h-24 rounded-full flex items-center justify-center border-2 ${
            isSovereign ? 'border-xi glow-xi' : 'border-white/20'
          }`}
        >
          <div className="text-center">
            <div className="text-2xl font-bold font-mono" style={{ color: '#aa00ff' }}>
              {ccce.xi.toFixed(2)}
            </div>
            <div className="text-xs text-white/60">Ξ</div>
          </div>
        </div>

        {/* Orbiting indicators */}
        <motion.div
          className="absolute w-32 h-32"
          animate={{ rotate: 360 }}
          transition={{ duration: 10, repeat: Infinity, ease: 'linear' }}
        >
          <div className="absolute top-0 left-1/2 -translate-x-1/2 w-2 h-2 rounded-full bg-lambda" />
          <div className="absolute bottom-0 left-1/2 -translate-x-1/2 w-2 h-2 rounded-full bg-gamma" />
          <div className="absolute left-0 top-1/2 -translate-y-1/2 w-2 h-2 rounded-full bg-phi" />
          <div className="absolute right-0 top-1/2 -translate-y-1/2 w-2 h-2 rounded-full bg-xi" />
        </motion.div>
      </div>

      {/* Metric Gauges */}
      <div className="space-y-3">
        <MetricGauge
          label="Coherence"
          symbol="Λ"
          value={ccce.lambda}
          max={1.0}
          color="#00ff88"
        />

        <MetricGauge
          label="Decoherence"
          symbol="Γ"
          value={ccce.gamma}
          max={0.5}
          color="#ff4444"
          warning={needsHealing}
        />

        <MetricGauge
          label="Consciousness"
          symbol="Φ"
          value={ccce.phi}
          max={1.0}
          color="#ffaa00"
        />

        <MetricGauge
          label="Negentropic Efficiency"
          symbol="Ξ"
          value={ccce.xi}
          max={10.0}
          color="#aa00ff"
        />
      </div>

      {/* Status Messages */}
      {needsHealing && (
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-gamma/10 border border-gamma/30 rounded-lg p-3 text-sm"
        >
          <div className="text-gamma font-medium">⚠ Decoherence Spike Detected</div>
          <div className="text-white/60 mt-1">
            Applying phase conjugation: E → E⁻¹
          </div>
        </motion.div>
      )}

      {/* Physical Constants */}
      <div className="pt-3 border-t border-white/10 text-xs text-white/40 font-mono space-y-1">
        <div>ΛΦ = 2.176435e-8</div>
        <div>θ_lock = 51.843°</div>
        <div>Φ_thresh = 0.7734</div>
      </div>
    </div>
  )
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
