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

import { useState, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { 
  Wallet, 
  X, 
  Check, 
  Copy, 
  RefreshCw,
  Sparkles
} from 'lucide-react';
import { useQuantumOSStore } from '@/lib/store';
import { generateMinerAddress, truncateAddress } from '@/lib/utils';

// Self-contained wallet component with internal modal state
export function WalletButton() {
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [address, setAddress] = useState('');
  const [isGenerating, setIsGenerating] = useState(false);
  const { isConnected, minerAddress, currentMiner, connect, disconnect } = useQuantumOSStore();

  const handleGenerate = useCallback(() => {
    setIsGenerating(true);
    setTimeout(() => {
      setAddress(generateMinerAddress());
      setIsGenerating(false);
    }, 500);
  }, []);

  const handleConnect = useCallback(() => {
    if (address) {
      connect(address);
      setIsModalOpen(false);
    }
  }, [address, connect]);

  const handleCopy = useCallback(() => {
    navigator.clipboard.writeText(address);
  }, [address]);

  const openModal = useCallback(() => {
    setIsModalOpen(true);
    if (!address) {
      handleGenerate();
    }
  }, [address, handleGenerate]);

  const closeModal = useCallback(() => {
    setIsModalOpen(false);
  }, []);

  // Connected state UI
  if (isConnected && currentMiner) {
    return (
      <div className="flex items-center gap-2">
        <div className="bg-quantum-surface border border-quantum-border rounded-lg px-4 py-2 flex items-center gap-3">
          <div className="w-2 h-2 rounded-full bg-aura animate-pulse" />
          <div className="text-sm">
            <div className="text-gray-400">Balance</div>
            <div className="font-mono text-qbyte-gold font-medium">
              {currentMiner.qbyteBalance.toLocaleString()} QByte
            </div>
          </div>
        </div>
        <button
          onClick={openModal}
          className="bg-quantum-surface border border-quantum-border rounded-lg px-4 py-2 hover:bg-quantum-border transition-colors"
        >
          <div className="flex items-center gap-2">
            <Wallet className="w-4 h-4 text-qbyte" />
            <span className="font-mono text-sm text-white">
              {truncateAddress(minerAddress, 4)}
            </span>
          </div>
        </button>
        <button
          onClick={disconnect}
          className="p-2 hover:bg-entropy/20 rounded-lg transition-colors"
          title="Disconnect"
        >
          <X className="w-4 h-4 text-entropy" />
        </button>
        
        {/* Modal */}
        <AnimatePresence>
          {isModalOpen && (
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm"
              onClick={closeModal}
            >
              <motion.div
                initial={{ scale: 0.9, opacity: 0 }}
                animate={{ scale: 1, opacity: 1 }}
                exit={{ scale: 0.9, opacity: 0 }}
                className="bg-quantum-surface border border-quantum-border rounded-2xl p-6 w-full max-w-md mx-4"
                onClick={(e) => e.stopPropagation()}
              >
                <div className="flex items-center justify-between mb-6">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-xl bg-qbyte/20 flex items-center justify-center">
                      <Wallet className="w-5 h-5 text-qbyte" />
                    </div>
                    <div>
                      <h2 className="text-lg font-bold text-white">Wallet Connected</h2>
                      <p className="text-sm text-gray-400">Manage your miner wallet</p>
                    </div>
                  </div>
                  <button 
                    onClick={closeModal}
                    className="p-2 hover:bg-quantum-border rounded-lg transition-colors"
                  >
                    <X className="w-5 h-5 text-gray-400" />
                  </button>
                </div>
                <div className="space-y-4">
                  <div className="bg-quantum-dark rounded-lg p-4">
                    <div className="text-gray-400 text-sm mb-1">Address</div>
                    <div className="font-mono text-white break-all">{minerAddress}</div>
                  </div>
                  <div className="bg-quantum-dark rounded-lg p-4">
                    <div className="text-gray-400 text-sm mb-1">QByte Balance</div>
                    <div className="text-2xl font-bold text-qbyte-gold">{currentMiner.qbyteBalance.toLocaleString()}</div>
                  </div>
                  <motion.button
                    whileHover={{ scale: 1.02 }}
                    whileTap={{ scale: 0.98 }}
                    onClick={() => { disconnect(); closeModal(); }}
                    className="w-full bg-entropy/20 border border-entropy/50 py-3 rounded-lg font-medium text-entropy flex items-center justify-center gap-2"
                  >
                    <X className="w-5 h-5" />
                    Disconnect Wallet
                  </motion.button>
                </div>
              </motion.div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    );
  }

  // Disconnected state UI
  return (
    <>
      <motion.button
        whileHover={{ scale: 1.02 }}
        whileTap={{ scale: 0.98 }}
        onClick={openModal}
        className="bg-gradient-to-r from-qbyte to-aiden px-6 py-2 rounded-lg font-medium text-white flex items-center gap-2"
      >
        <Wallet className="w-4 h-4" />
        Connect
      </motion.button>
      
      {/* Connect Modal */}
      <AnimatePresence>
        {isModalOpen && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 backdrop-blur-sm"
            onClick={closeModal}
          >
            <motion.div
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              exit={{ scale: 0.9, opacity: 0 }}
              className="bg-quantum-surface border border-quantum-border rounded-2xl p-6 w-full max-w-md mx-4"
              onClick={(e) => e.stopPropagation()}
            >
              {/* Header */}
              <div className="flex items-center justify-between mb-6">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-qbyte/20 flex items-center justify-center">
                    <Wallet className="w-5 h-5 text-qbyte" />
                  </div>
                  <div>
                    <h2 className="text-lg font-bold text-white">Connect to Mine</h2>
                    <p className="text-sm text-gray-400">Generate or enter your miner address</p>
                  </div>
                </div>
                <button 
                  onClick={closeModal}
                  className="p-2 hover:bg-quantum-border rounded-lg transition-colors"
                >
                  <X className="w-5 h-5 text-gray-400" />
                </button>
              </div>

              {/* Address Input */}
              <div className="space-y-4">
                <div className="relative">
                  <input
                    type="text"
                    value={address}
                    onChange={(e) => setAddress(e.target.value)}
                    placeholder="0x..."
                    className="w-full bg-quantum-dark border border-quantum-border rounded-lg px-4 py-3 pr-24 font-mono text-sm text-white placeholder:text-gray-600 focus:outline-none focus:border-qbyte/50"
                  />
                  <div className="absolute right-2 top-1/2 -translate-y-1/2 flex items-center gap-1">
                    <button
                      onClick={handleCopy}
                      className="p-2 hover:bg-quantum-border rounded-lg transition-colors"
                      title="Copy"
                    >
                      <Copy className="w-4 h-4 text-gray-400" />
                    </button>
                    <button
                      onClick={handleGenerate}
                      className="p-2 hover:bg-quantum-border rounded-lg transition-colors"
                      title="Generate new"
                    >
                      <RefreshCw className={`w-4 h-4 text-gray-400 ${isGenerating ? 'animate-spin' : ''}`} />
                    </button>
                  </div>
                </div>

                <div className="text-xs text-gray-500 text-center">
                  Your miner address is used to track your QByte rewards
                </div>

                {/* Connect Button */}
                <motion.button
                  whileHover={{ scale: 1.02 }}
                  whileTap={{ scale: 0.98 }}
                  onClick={handleConnect}
                  disabled={!address}
                  className="w-full bg-gradient-to-r from-qbyte to-aiden py-3 rounded-lg font-medium text-white flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  <Sparkles className="w-5 h-5" />
                  Connect & Start Mining
                </motion.button>

                {/* Info */}
                <div className="bg-quantum-dark rounded-lg p-4 text-sm">
                  <div className="flex items-start gap-3">
                    <div className="w-8 h-8 rounded-lg bg-aura/20 flex items-center justify-center flex-shrink-0">
                      <Check className="w-4 h-4 text-aura" />
                    </div>
                    <div>
                      <div className="font-medium text-white">Proof-of-Coherence Mining</div>
                      <div className="text-gray-400 mt-1">
                        QByte rewards are based on your quantum coherence (Λ) and consciousness (Φ) metrics.
                        Higher coherence = more rewards!
                      </div>
                    </div>
                  </div>
                </div>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
    </>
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
