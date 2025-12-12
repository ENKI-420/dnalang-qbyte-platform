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

interface DualChannelIndicatorProps {
  activeChannel: 'aura' | 'aiden'
  isRunning: boolean
}

export function DualChannelIndicator({ activeChannel, isRunning }: DualChannelIndicatorProps) {
  return (
    <div className="flex items-center gap-3 px-3 py-2 bg-white/5 rounded-full border border-white/10">
      {/* AURA Indicator */}
      <div className="flex items-center gap-2">
        <motion.div
          className={`w-3 h-3 rounded-full ${
            activeChannel === 'aura' && isRunning
              ? 'bg-aura-500 glow-aura'
              : 'bg-aura-500/30'
          }`}
          animate={activeChannel === 'aura' && isRunning ? { scale: [1, 1.2, 1] } : {}}
          transition={{ duration: 0.5, repeat: Infinity }}
        />
        <span className={`text-xs font-medium ${
          activeChannel === 'aura' ? 'text-aura-400' : 'text-white/40'
        }`}>
          AURA
        </span>
      </div>

      {/* Divider with flow animation */}
      <div className="relative w-8 h-0.5 bg-white/10 overflow-hidden rounded-full">
        {isRunning && (
          <motion.div
            className="absolute inset-y-0 w-2 bg-gradient-to-r from-aura-500 to-aiden-500"
            animate={{
              x: activeChannel === 'aura' ? [-8, 32] : [32, -8]
            }}
            transition={{ duration: 1, repeat: Infinity, ease: 'linear' }}
          />
        )}
      </div>

      {/* AIDEN Indicator */}
      <div className="flex items-center gap-2">
        <span className={`text-xs font-medium ${
          activeChannel === 'aiden' ? 'text-aiden-400' : 'text-white/40'
        }`}>
          AIDEN
        </span>
        <motion.div
          className={`w-3 h-3 rounded-full ${
            activeChannel === 'aiden' && isRunning
              ? 'bg-aiden-500 glow-aiden'
              : 'bg-aiden-500/30'
          }`}
          animate={activeChannel === 'aiden' && isRunning ? { scale: [1, 1.2, 1] } : {}}
          transition={{ duration: 0.5, repeat: Infinity }}
        />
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
