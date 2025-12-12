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

import { motion, AnimatePresence } from 'framer-motion'

interface CCCEState {
  lambda: number
  gamma: number
  phi: number
  xi: number
}

interface TelemetryEntry {
  timestamp: Date
  event: string
  data: Record<string, any>
  ccce: CCCEState
}

interface TelemetryPanelProps {
  entries: TelemetryEntry[]
}

const eventColors: Record<string, string> = {
  goal_submitted: 'text-aiden-400',
  tasks_generated: 'text-aura-400',
  task_started: 'text-phi',
  task_completed: 'text-lambda',
  phase_conjugate_healing: 'text-gamma',
  agent_stopped: 'text-gamma',
  goal_completed: 'text-xi',
}

export function TelemetryPanel({ entries }: TelemetryPanelProps) {
  return (
    <div className="bg-black/50 border border-white/10 rounded-lg overflow-hidden h-[600px] flex flex-col">
      <div className="px-4 py-3 border-b border-white/10 flex items-center justify-between shrink-0">
        <h3 className="font-medium">Telemetry Stream</h3>
        <span className="text-xs text-white/40">{entries.length} events</span>
      </div>

      <div className="flex-1 overflow-y-auto">
        {entries.length === 0 ? (
          <div className="h-full flex items-center justify-center text-white/40 text-sm">
            Waiting for telemetry...
          </div>
        ) : (
          <div className="divide-y divide-white/5">
            <AnimatePresence mode="popLayout">
              {entries.map((entry, idx) => (
                <motion.div
                  key={`${entry.timestamp.getTime()}-${idx}`}
                  initial={{ opacity: 0, y: -10 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0 }}
                  className="p-3 hover:bg-white/5 transition-colors"
                >
                  {/* Timestamp */}
                  <div className="text-[10px] text-white/40 font-mono mb-1">
                    {entry.timestamp.toISOString().split('T')[1].split('.')[0]}
                  </div>

                  {/* Event */}
                  <div className={`text-sm font-medium ${eventColors[entry.event] || 'text-white'}`}>
                    {entry.event.replace(/_/g, ' ')}
                  </div>

                  {/* Data */}
                  {Object.keys(entry.data).length > 0 && (
                    <div className="mt-1 text-xs text-white/60 font-mono">
                      {Object.entries(entry.data).map(([key, value]) => (
                        <div key={key}>
                          {key}: {typeof value === 'number' ? value.toFixed(4) : String(value).slice(0, 50)}
                        </div>
                      ))}
                    </div>
                  )}

                  {/* CCCE Mini Display */}
                  <div className="mt-2 flex gap-2 text-[10px] font-mono">
                    <span className="text-lambda">Λ{entry.ccce.lambda.toFixed(2)}</span>
                    <span className="text-gamma">Γ{entry.ccce.gamma.toFixed(2)}</span>
                    <span className="text-phi">Φ{entry.ccce.phi.toFixed(2)}</span>
                    <span className="text-xi">Ξ{entry.ccce.xi.toFixed(2)}</span>
                  </div>
                </motion.div>
              ))}
            </AnimatePresence>
          </div>
        )}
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
