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

import { motion, AnimatePresence } from 'framer-motion';
import { 
  Pickaxe, 
  Coins, 
  TrendingUp, 
  Clock, 
  Hash, 
  Zap,
  Play,
  Square,
  RefreshCw
} from 'lucide-react';
import { useQuantumOSStore } from '@/lib/store';
import { formatNumber, truncateAddress } from '@/lib/utils';

export function MiningDashboard() {
  const { 
    miningStats, 
    recentBlocks, 
    currentMiner,
    isMiningActive,
    isConnected,
    startMining,
    stopMining,
  } = useQuantumOSStore();

  return (
    <div className="space-y-6">
      {/* Mining Stats */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatCard 
          icon={Coins}
          label="Total QByte Mined"
          value={formatNumber(miningStats.totalQBytes)}
          color="text-qbyte-gold"
        />
        <StatCard 
          icon={Hash}
          label="Blocks Mined"
          value={miningStats.totalBlocks.toString()}
          color="text-qbyte"
        />
        <StatCard 
          icon={TrendingUp}
          label="Hash Rate"
          value={`${miningStats.hashRate.toFixed(2)} H/s`}
          color="text-aura"
        />
        <StatCard 
          icon={Zap}
          label="Difficulty"
          value={miningStats.difficulty.toFixed(2)}
          color="text-nova"
        />
      </div>

      {/* Mining Controls */}
      <div className="bg-quantum-surface border border-quantum-border rounded-xl p-6">
        <div className="flex items-center justify-between mb-6">
          <div>
            <h2 className="text-xl font-bold text-white flex items-center gap-2">
              <Pickaxe className="w-6 h-6 text-qbyte" />
              QByte Mining
            </h2>
            <p className="text-sm text-gray-400 mt-1">
              Mine QByte tokens through proof-of-coherence
            </p>
          </div>
          
          {isConnected ? (
            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              onClick={isMiningActive ? stopMining : startMining}
              className={`flex items-center gap-2 px-6 py-3 rounded-lg font-medium transition-colors ${
                isMiningActive 
                  ? 'bg-entropy/20 text-entropy border border-entropy/30 hover:bg-entropy/30'
                  : 'bg-qbyte/20 text-qbyte border border-qbyte/30 hover:bg-qbyte/30'
              }`}
            >
              {isMiningActive ? (
                <>
                  <Square className="w-5 h-5" />
                  Stop Mining
                </>
              ) : (
                <>
                  <Play className="w-5 h-5" />
                  Start Mining
                </>
              )}
            </motion.button>
          ) : (
            <div className="text-sm text-gray-500">
              Connect wallet to start mining
            </div>
          )}
        </div>

        {/* Mining Animation */}
        {isMiningActive && (
          <motion.div 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="mb-6"
          >
            <div className="flex items-center gap-4 p-4 bg-qbyte/10 rounded-lg border border-qbyte/20">
              <motion.div
                animate={{ rotate: 360 }}
                transition={{ duration: 2, repeat: Infinity, ease: 'linear' }}
              >
                <RefreshCw className="w-8 h-8 text-qbyte" />
              </motion.div>
              <div>
                <div className="text-lg font-medium text-qbyte">Mining Active</div>
                <div className="text-sm text-gray-400">
                  Searching for coherent blocks...
                </div>
              </div>
            </div>
          </motion.div>
        )}

        {/* Miner Stats */}
        {currentMiner && (
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4 p-4 bg-quantum-dark rounded-lg">
            <div>
              <div className="text-sm text-gray-500">Your Balance</div>
              <div className="text-xl font-bold text-qbyte-gold">
                {formatNumber(currentMiner.qbyteBalance)} QByte
              </div>
            </div>
            <div>
              <div className="text-sm text-gray-500">Blocks Found</div>
              <div className="text-xl font-bold text-white">
                {currentMiner.blocksFound}
              </div>
            </div>
            <div>
              <div className="text-sm text-gray-500">Avg Coherence</div>
              <div className="text-xl font-bold text-aura">
                {(currentMiner.averageLambda * 100).toFixed(1)}%
              </div>
            </div>
            <div>
              <div className="text-sm text-gray-500">Address</div>
              <div className="text-sm font-mono text-gray-400">
                {truncateAddress(currentMiner.address, 6)}
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Recent Blocks */}
      <div className="bg-quantum-surface border border-quantum-border rounded-xl p-6">
        <h3 className="text-lg font-medium text-white mb-4 flex items-center gap-2">
          <Clock className="w-5 h-5 text-gray-400" />
          Recent Blocks
        </h3>
        
        <div className="space-y-2">
          <AnimatePresence>
            {recentBlocks.slice().reverse().map((block, index) => (
              <motion.div
                key={block.blockNumber}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
                transition={{ delay: index * 0.05 }}
                className="flex items-center justify-between p-3 bg-quantum-dark rounded-lg hover:bg-quantum-border/30 transition-colors"
              >
                <div className="flex items-center gap-4">
                  <div className="w-10 h-10 rounded-lg bg-qbyte/20 flex items-center justify-center">
                    <span className="text-sm font-mono text-qbyte">#{block.blockNumber}</span>
                  </div>
                  <div>
                    <div className="font-mono text-sm text-gray-400">
                      {block.hash.slice(0, 16)}...
                    </div>
                    <div className="text-xs text-gray-500">
                      Λ: {(block.metrics.coherence * 100).toFixed(1)}% • 
                      Φ: {(block.metrics.consciousness * 100).toFixed(1)}%
                    </div>
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-qbyte-gold font-medium">
                    +{formatNumber(block.reward)} QByte
                  </div>
                  <div className="text-xs text-gray-500">
                    {new Date(block.timestamp).toLocaleTimeString()}
                  </div>
                </div>
              </motion.div>
            ))}
          </AnimatePresence>
          
          {recentBlocks.length === 0 && (
            <div className="text-center py-8 text-gray-500">
              No blocks mined yet. Start mining to earn QByte!
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

function StatCard({ 
  icon: Icon, 
  label, 
  value, 
  color 
}: { 
  icon: any; 
  label: string; 
  value: string; 
  color: string;
}) {
  return (
    <motion.div 
      initial={{ opacity: 0, scale: 0.95 }}
      animate={{ opacity: 1, scale: 1 }}
      className="bg-quantum-surface border border-quantum-border rounded-xl p-4"
    >
      <div className="flex items-center gap-2 mb-2">
        <Icon className={`w-5 h-5 ${color} opacity-70`} />
        <span className="text-sm text-gray-400">{label}</span>
      </div>
      <div className={`text-2xl font-bold font-mono ${color}`}>
        {value}
      </div>
    </motion.div>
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
