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

import { useEffect, useRef } from 'react';
import { motion } from 'framer-motion';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, AreaChart, Area } from 'recharts';
import { useQuantumOSStore } from '@/lib/store';
import { THETA_LOCK, PHI_THRESHOLD } from '@/quantum-os/kernel';

export function CRSMVisualization() {
  const { crsmHistory, crsmState } = useQuantumOSStore();
  
  // Prepare chart data
  const chartData = crsmHistory.slice(-50).map((state, index) => ({
    index,
    lambda: state.lambda * 100,
    phi: state.phi * 180 / Math.PI,
    gamma: state.gamma_c * 100,
    zeta: state.zeta * 100,
  }));

  return (
    <div className="space-y-6">
      {/* 6D State Vector Display */}
      <div className="bg-quantum-surface border border-quantum-border rounded-xl p-6">
        <h3 className="text-lg font-medium text-white mb-4">
          Ψ_exec State Vector
        </h3>
        <div className="grid grid-cols-6 gap-2">
          {[
            { dim: 'x', value: crsmState.x.toFixed(4), label: 'Spatial', color: 'text-blue-400' },
            { dim: 't', value: crsmState.t.toFixed(2), label: 'Temporal', color: 'text-purple-400' },
            { dim: 'φ', value: `${(crsmState.phi * 180 / Math.PI).toFixed(1)}°`, label: 'Phase', color: 'text-aiden' },
            { dim: 'Λ', value: (crsmState.lambda * 100).toFixed(1) + '%', label: 'Coherence', color: 'text-aura' },
            { dim: 'Γᶜ', value: (crsmState.gamma_c * 100).toFixed(2) + '%', label: 'Curvature', color: 'text-entropy' },
            { dim: 'ζ', value: (crsmState.zeta * 100).toFixed(1) + '%', label: 'Transport', color: 'text-qbyte' },
          ].map((item) => (
            <div key={item.dim} className="text-center p-3 bg-quantum-dark rounded-lg">
              <div className={`text-2xl font-mono font-bold ${item.color}`}>
                {item.value}
              </div>
              <div className="text-xs text-gray-500 mt-1">{item.dim}</div>
              <div className="text-xs text-gray-600">{item.label}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Coherence & Decoherence Chart */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-quantum-surface border border-quantum-border rounded-xl p-6">
          <h3 className="text-lg font-medium text-white mb-4">
            Λ-Coherence Evolution
          </h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData}>
                <defs>
                  <linearGradient id="coherenceGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#00ffcc" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="#00ffcc" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#2a2a3a" />
                <XAxis dataKey="index" stroke="#666" fontSize={10} />
                <YAxis stroke="#666" fontSize={10} domain={[0, 100]} />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#1a1a24', 
                    border: '1px solid #2a2a3a',
                    borderRadius: '8px'
                  }} 
                />
                <Area 
                  type="monotone" 
                  dataKey="lambda" 
                  stroke="#00ffcc" 
                  fillOpacity={1} 
                  fill="url(#coherenceGradient)"
                  strokeWidth={2}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-quantum-surface border border-quantum-border rounded-xl p-6">
          <h3 className="text-lg font-medium text-white mb-4">
            Γ-Decoherence Curvature
          </h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={chartData}>
                <defs>
                  <linearGradient id="decoherenceGradient" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#ff3366" stopOpacity={0.3}/>
                    <stop offset="95%" stopColor="#ff3366" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#2a2a3a" />
                <XAxis dataKey="index" stroke="#666" fontSize={10} />
                <YAxis stroke="#666" fontSize={10} domain={[0, 20]} />
                <Tooltip 
                  contentStyle={{ 
                    backgroundColor: '#1a1a24', 
                    border: '1px solid #2a2a3a',
                    borderRadius: '8px'
                  }} 
                />
                <Area 
                  type="monotone" 
                  dataKey="gamma" 
                  stroke="#ff3366" 
                  fillOpacity={1} 
                  fill="url(#decoherenceGradient)"
                  strokeWidth={2}
                />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Phase & Transport */}
      <div className="bg-quantum-surface border border-quantum-border rounded-xl p-6">
        <h3 className="text-lg font-medium text-white mb-4">
          Phase (φ) & Transport (ζ) Evolution
        </h3>
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#2a2a3a" />
              <XAxis dataKey="index" stroke="#666" fontSize={10} />
              <YAxis stroke="#666" fontSize={10} />
              <Tooltip 
                contentStyle={{ 
                  backgroundColor: '#1a1a24', 
                  border: '1px solid #2a2a3a',
                  borderRadius: '8px'
                }} 
              />
              <Line 
                type="monotone" 
                dataKey="phi" 
                stroke="#ff00ff" 
                strokeWidth={2}
                dot={false}
                name="Phase (φ)"
              />
              <Line 
                type="monotone" 
                dataKey="zeta" 
                stroke="#9945FF" 
                strokeWidth={2}
                dot={false}
                name="Transport (ζ)"
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </div>

      {/* CRSM Hamiltonian Display */}
      <div className="bg-quantum-surface border border-quantum-border rounded-xl p-6">
        <h3 className="text-lg font-medium text-white mb-4">
          CRSM Hamiltonian ℋ_CRSM
        </h3>
        <div className="font-mono text-sm bg-quantum-dark p-4 rounded-lg overflow-x-auto">
          <div className="text-gray-400 mb-2">
            ℋ_CRSM = p_x² + ω_φ²φ² + αΛ⁻¹ + βΓᶜ + γ|∇ζ|
          </div>
          <div className="grid grid-cols-2 md:grid-cols-5 gap-4 mt-4">
            <div>
              <span className="text-gray-500">p_x² = </span>
              <span className="text-blue-400">{(0).toFixed(4)}</span>
            </div>
            <div>
              <span className="text-gray-500">ω_φ²φ² = </span>
              <span className="text-aiden">{((2 * Math.PI * 2.176435e-8) ** 2 * crsmState.phi ** 2).toExponential(4)}</span>
            </div>
            <div>
              <span className="text-gray-500">αΛ⁻¹ = </span>
              <span className="text-aura">{(1 / Math.max(crsmState.lambda, 0.01)).toFixed(4)}</span>
            </div>
            <div>
              <span className="text-gray-500">βΓᶜ = </span>
              <span className="text-entropy">{(0.5 * crsmState.gamma_c).toFixed(6)}</span>
            </div>
            <div>
              <span className="text-gray-500">γ|∇ζ| = </span>
              <span className="text-qbyte">{(0.3 * Math.abs(crsmState.zeta)).toFixed(6)}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export function BlochSphere() {
  const canvasRef = useRef<HTMLCanvasElement>(null);
  const { crsmState } = useQuantumOSStore();
  
  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    
    const ctx = canvas.getContext('2d');
    if (!ctx) return;
    
    const width = canvas.width;
    const height = canvas.height;
    const centerX = width / 2;
    const centerY = height / 2;
    const radius = Math.min(width, height) * 0.35;
    
    // Clear
    ctx.fillStyle = '#111119';
    ctx.fillRect(0, 0, width, height);
    
    // Draw sphere outline
    ctx.strokeStyle = '#2a2a3a';
    ctx.lineWidth = 1;
    ctx.beginPath();
    ctx.arc(centerX, centerY, radius, 0, Math.PI * 2);
    ctx.stroke();
    
    // Draw equator
    ctx.beginPath();
    ctx.ellipse(centerX, centerY, radius, radius * 0.3, 0, 0, Math.PI * 2);
    ctx.stroke();
    
    // Draw meridian
    ctx.beginPath();
    ctx.ellipse(centerX, centerY, radius * 0.3, radius, 0, 0, Math.PI * 2);
    ctx.stroke();
    
    // Calculate Bloch vector from state
    const theta = crsmState.phi; // Use phase as theta
    const phi_angle = crsmState.zeta * Math.PI * 2; // Use zeta as phi
    
    const x = Math.sin(theta) * Math.cos(phi_angle);
    const y = Math.sin(theta) * Math.sin(phi_angle);
    const z = Math.cos(theta);
    
    // Project to 2D
    const projX = centerX + x * radius * crsmState.lambda;
    const projY = centerY - z * radius * crsmState.lambda - y * radius * 0.3 * crsmState.lambda;
    
    // Draw state vector
    ctx.strokeStyle = '#00ffcc';
    ctx.lineWidth = 2;
    ctx.beginPath();
    ctx.moveTo(centerX, centerY);
    ctx.lineTo(projX, projY);
    ctx.stroke();
    
    // Draw state point
    ctx.fillStyle = '#00ffcc';
    ctx.beginPath();
    ctx.arc(projX, projY, 6, 0, Math.PI * 2);
    ctx.fill();
    
    // Glow effect
    const gradient = ctx.createRadialGradient(projX, projY, 0, projX, projY, 20);
    gradient.addColorStop(0, 'rgba(0, 255, 204, 0.5)');
    gradient.addColorStop(1, 'rgba(0, 255, 204, 0)');
    ctx.fillStyle = gradient;
    ctx.beginPath();
    ctx.arc(projX, projY, 20, 0, Math.PI * 2);
    ctx.fill();
    
    // Labels
    ctx.fillStyle = '#666';
    ctx.font = '12px monospace';
    ctx.fillText('|0⟩', centerX - 8, centerY - radius - 10);
    ctx.fillText('|1⟩', centerX - 8, centerY + radius + 20);
    ctx.fillText('|+⟩', centerX + radius + 10, centerY + 4);
    ctx.fillText('|-⟩', centerX - radius - 25, centerY + 4);
    
  }, [crsmState]);
  
  return (
    <div className="bg-quantum-surface border border-quantum-border rounded-xl p-6">
      <h3 className="text-lg font-medium text-white mb-4">
        Quantum State Visualization
      </h3>
      <div className="flex justify-center">
        <canvas 
          ref={canvasRef} 
          width={300} 
          height={300}
          className="rounded-lg"
        />
      </div>
      <div className="mt-4 text-center text-sm text-gray-400">
        Bloch sphere projection of CRSM state vector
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
