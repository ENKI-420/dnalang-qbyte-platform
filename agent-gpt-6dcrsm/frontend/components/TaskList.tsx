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
import { CheckCircle, Circle, Loader, XCircle, Search, Code, BarChart, Play } from 'lucide-react'

interface Task {
  id: string
  description: string
  tool: string
  status: 'pending' | 'in_progress' | 'completed' | 'failed'
  result?: string
}

interface TaskListProps {
  tasks: Task[]
}

const toolIcons: Record<string, typeof Search> = {
  search: Search,
  code: Code,
  analyze: BarChart,
  execute: Play,
}

const statusConfig: Record<string, {
  icon: typeof Circle
  color: string
  bg: string
  border: string
  animate?: boolean
}> = {
  pending: {
    icon: Circle,
    color: 'text-white/40',
    bg: 'bg-white/5',
    border: 'border-white/10',
  },
  in_progress: {
    icon: Loader,
    color: 'text-aura-400',
    bg: 'bg-aura-500/10',
    border: 'border-aura-500/30',
    animate: true,
  },
  completed: {
    icon: CheckCircle,
    color: 'text-lambda',
    bg: 'bg-lambda/10',
    border: 'border-lambda/30',
  },
  failed: {
    icon: XCircle,
    color: 'text-gamma',
    bg: 'bg-gamma/10',
    border: 'border-gamma/30',
  },
}

export function TaskList({ tasks }: TaskListProps) {
  if (tasks.length === 0) {
    return (
      <div className="bg-black/50 border border-white/10 rounded-lg p-6 text-center text-white/40">
        No tasks yet. Enter a goal to generate tasks.
      </div>
    )
  }

  return (
    <div className="bg-black/50 border border-white/10 rounded-lg overflow-hidden">
      <div className="px-4 py-3 border-b border-white/10 flex items-center justify-between">
        <h3 className="font-medium">Task Execution</h3>
        <span className="text-sm text-white/60">
          {tasks.filter(t => t.status === 'completed').length}/{tasks.length} completed
        </span>
      </div>

      <div className="divide-y divide-white/5">
        <AnimatePresence mode="popLayout">
          {tasks.map((task, index) => {
            const config = statusConfig[task.status]
            const StatusIcon = config.icon
            const ToolIcon = toolIcons[task.tool] || Circle

            return (
              <motion.div
                key={task.id}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
                transition={{ delay: index * 0.1 }}
                className={`p-4 ${config.bg} border-l-2 ${config.border}`}
              >
                <div className="flex items-start gap-3">
                  {/* Status Icon */}
                  <motion.div
                    className={config.color}
                    animate={config.animate ? { rotate: 360 } : {}}
                    transition={config.animate ? { duration: 1, repeat: Infinity, ease: 'linear' } : {}}
                  >
                    <StatusIcon size={20} />
                  </motion.div>

                  {/* Task Content */}
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <span className="text-sm font-medium">{task.description}</span>
                      <span className={`inline-flex items-center gap-1 px-2 py-0.5 rounded text-xs ${config.bg} ${config.border} border`}>
                        <ToolIcon size={12} />
                        {task.tool}
                      </span>
                    </div>

                    {task.result && (
                      <motion.div
                        initial={{ opacity: 0, height: 0 }}
                        animate={{ opacity: 1, height: 'auto' }}
                        className="mt-2 text-sm text-white/60 font-mono"
                      >
                        → {task.result}
                      </motion.div>
                    )}
                  </div>

                  {/* Task Index */}
                  <span className="text-xs text-white/40 font-mono">
                    #{index + 1}
                  </span>
                </div>
              </motion.div>
            )
          })}
        </AnimatePresence>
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
