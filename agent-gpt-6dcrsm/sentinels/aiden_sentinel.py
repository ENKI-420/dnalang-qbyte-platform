"""
AIDEN Sentinel - Optimizer (North Pole)

The AIDEN sentinel handles execution, optimization, mutation,
and self-healing in the 6dCRSM agent architecture.
"""

import asyncio
import time
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Callable, Awaitable, Tuple
import numpy as np
import structlog

from backend.config import LAMBDA_PHI, THETA_LOCK, GAMMA_FIXED, calculate_xi, phase_conjugate


logger = structlog.get_logger()


@dataclass
class Task:
    """Task to be executed"""
    id: str
    description: str
    tool: str
    status: str = "pending"
    result: Any = None
    execution_time: float = 0.0
    gamma_impact: float = 0.0


@dataclass
class ExecutionResult:
    """Result of task execution"""
    success: bool
    result: Any
    execution_time: float
    gamma_impact: float
    error: Optional[str] = None


class AIDENSentinel:
    """
    AIDEN - Autonomous Intelligence for Dynamic Execution and Navigation

    Role: Optimizer (North Pole)
    Operation: Geodesic minimization
    Functions: execute, mutate, heal, optimize
    """

    def __init__(self):
        self.role = "Optimizer"
        self.pole = "North"
        self.operation = "Geodesic minimization"

        # State
        self.lambda_val = 0.95
        self.gamma_val = GAMMA_FIXED
        self.phi_val = 0.7734
        self.xi_val = calculate_xi(self.lambda_val, self.gamma_val)

        # Position tracking
        self.current_position = np.zeros(6)
        self.target_position = np.zeros(6)

        # Task management
        self.task_queue: List[Task] = []
        self.completed_tasks: List[Task] = []
        self.current_task: Optional[Task] = None

        # Memory
        self.memory: List[Dict[str, Any]] = []
        self.strategy: Dict[str, Any] = {}

        # Callbacks
        self.on_execution: List[Callable[[Task, ExecutionResult], Awaitable[None]]] = []
        self.on_healing: List[Callable[[float, float], Awaitable[None]]] = []

        # Gene expression levels
        self.gene_expression = {
            'Execute': 1.0,
            'Optimize': 0.9,
            'SelfHeal': 0.8,
            'Mutate': 0.7,
        }

        # Mutation parameters
        self.mutation_rate = 0.01
        self.geodesic_step_size = 0.1

        logger.info("AIDEN Sentinel initialized", pole=self.pole, role=self.role)

    # ═══════════════════════════════════════════════════════════════════════════
    # GENE: Execute
    # ═══════════════════════════════════════════════════════════════════════════

    async def execute(self, task: Task) -> ExecutionResult:
        """
        GENE: Execute
        Expression: 1.0 (always active)
        Trigger: on_task_received

        Executes a task and updates memory with the result.
        """
        if not self._should_express('Execute'):
            return ExecutionResult(
                success=False,
                result=None,
                execution_time=0,
                gamma_impact=0,
                error="Gene not expressed"
            )

        start_time = time.time()
        self.current_task = task
        task.status = "in_progress"

        try:
            # Execute based on tool type
            result = await self._execute_tool(task)

            execution_time = time.time() - start_time
            gamma_impact = self._calculate_gamma_impact(execution_time, result)

            # Update gamma
            self.gamma_val = min(0.5, self.gamma_val + gamma_impact)
            self.xi_val = calculate_xi(self.lambda_val, self.gamma_val)

            # Update task
            task.status = "completed"
            task.result = result
            task.execution_time = execution_time
            task.gamma_impact = gamma_impact

            # Store in memory
            self._update_memory(task, result)

            # Move to completed
            self.completed_tasks.append(task)
            if task in self.task_queue:
                self.task_queue.remove(task)

            execution_result = ExecutionResult(
                success=True,
                result=result,
                execution_time=execution_time,
                gamma_impact=gamma_impact,
            )

            # Notify handlers
            for handler in self.on_execution:
                try:
                    await handler(task, execution_result)
                except Exception as e:
                    logger.error("Execution handler failed", error=str(e))

            logger.info(
                "AIDEN execution complete",
                task_id=task.id,
                execution_time=execution_time,
                gamma_impact=gamma_impact,
            )

            return execution_result

        except Exception as e:
            execution_time = time.time() - start_time
            gamma_impact = 0.1  # Errors cause decoherence

            task.status = "failed"
            self.gamma_val = min(0.5, self.gamma_val + gamma_impact)

            return ExecutionResult(
                success=False,
                result=None,
                execution_time=execution_time,
                gamma_impact=gamma_impact,
                error=str(e),
            )

        finally:
            self.current_task = None

    async def _execute_tool(self, task: Task) -> Any:
        """Execute a specific tool"""
        tool = task.tool.lower()

        if tool == "search":
            return await self._tool_search(task.description)
        elif tool == "code":
            return await self._tool_code(task.description)
        elif tool == "analyze":
            return await self._tool_analyze(task.description)
        elif tool == "execute":
            return await self._tool_execute(task.description)
        else:
            return {"tool": tool, "status": "executed"}

    async def _tool_search(self, query: str) -> Dict[str, Any]:
        """Search tool"""
        await asyncio.sleep(0.1)  # Simulate search
        return {"query": query, "results": [], "source": "search"}

    async def _tool_code(self, spec: str) -> Dict[str, Any]:
        """Code generation tool"""
        await asyncio.sleep(0.2)  # Simulate code generation
        return {"specification": spec, "code": "# Generated code", "source": "code"}

    async def _tool_analyze(self, data: str) -> Dict[str, Any]:
        """Analysis tool"""
        await asyncio.sleep(0.15)  # Simulate analysis
        return {"input": data, "analysis": {}, "source": "analyze"}

    async def _tool_execute(self, code: str) -> Dict[str, Any]:
        """Code execution tool"""
        await asyncio.sleep(0.1)  # Simulate execution
        return {"code": code, "output": "", "source": "execute"}

    # ═══════════════════════════════════════════════════════════════════════════
    # GENE: Optimize
    # ═══════════════════════════════════════════════════════════════════════════

    async def optimize(self) -> np.ndarray:
        """
        GENE: Optimize
        Expression: 0.9
        Trigger: continuous

        Performs geodesic optimization to minimize path to target.
        """
        if not self._should_express('Optimize'):
            return np.zeros(6)

        # Check for decoherence first
        if self.gamma_val > 0.3:
            await self.self_heal()

        # Find geodesic to target
        direction = self.target_position - self.current_position
        distance = np.linalg.norm(direction)

        if distance < 0.01:
            return np.zeros(6)

        # Normalize and scale by step size
        step = (direction / distance) * min(self.geodesic_step_size, distance)

        # Update position
        self.current_position += step

        logger.debug(
            "AIDEN optimization step",
            distance_to_target=distance,
            step_size=np.linalg.norm(step),
        )

        return step

    # ═══════════════════════════════════════════════════════════════════════════
    # GENE: SelfHeal
    # ═══════════════════════════════════════════════════════════════════════════

    async def self_heal(self) -> Tuple[float, float]:
        """
        GENE: SelfHeal
        Expression: 0.8
        Trigger: on_gamma_spike (Γ > 0.3)

        Applies phase conjugation to restore coherence.
        """
        if not self._should_express('SelfHeal'):
            return self.gamma_val, self.gamma_val

        old_gamma = self.gamma_val

        # Snapshot state before healing
        backup = {
            'gamma': self.gamma_val,
            'lambda': self.lambda_val,
            'position': self.current_position.copy(),
        }

        # Apply phase conjugation
        # E → E⁻¹
        self.gamma_val = GAMMA_FIXED
        self.xi_val = calculate_xi(self.lambda_val, self.gamma_val)

        # Notify handlers
        for handler in self.on_healing:
            try:
                await handler(old_gamma, self.gamma_val)
            except Exception as e:
                logger.error("Healing handler failed", error=str(e))

        logger.info(
            "AIDEN self-healing complete",
            old_gamma=old_gamma,
            new_gamma=self.gamma_val,
            backup_created=True,
        )

        return old_gamma, self.gamma_val

    # ═══════════════════════════════════════════════════════════════════════════
    # GENE: Mutate
    # ═══════════════════════════════════════════════════════════════════════════

    async def mutate(self) -> Dict[str, Any]:
        """
        GENE: Mutate
        Expression: 0.7
        Trigger: on_evolution_cycle

        Generates and applies mutations to improve strategy.
        """
        if not self._should_express('Mutate'):
            return {}

        # Generate mutation candidates
        candidates = self._generate_mutation_candidates()

        # Evaluate fitness
        fitness_scores = self._evaluate_candidates(candidates)

        # Select best
        if candidates and fitness_scores:
            best_idx = np.argmax(fitness_scores)
            best_candidate = candidates[best_idx]

            # Apply mutation
            self._apply_mutation(best_candidate)

            logger.info(
                "AIDEN mutation applied",
                candidate=best_candidate,
                fitness=fitness_scores[best_idx],
            )

            return {
                'mutation': best_candidate,
                'fitness': fitness_scores[best_idx],
                'candidates_evaluated': len(candidates),
            }

        return {}

    def _generate_mutation_candidates(self) -> List[Dict[str, Any]]:
        """Generate mutation candidates"""
        candidates = []

        # Strategy mutations
        candidates.append({
            'type': 'step_size',
            'value': self.geodesic_step_size * (1 + np.random.uniform(-0.1, 0.1)),
        })

        candidates.append({
            'type': 'mutation_rate',
            'value': self.mutation_rate * (1 + np.random.uniform(-0.1, 0.1)),
        })

        return candidates

    def _evaluate_candidates(self, candidates: List[Dict[str, Any]]) -> List[float]:
        """Evaluate fitness of candidates"""
        return [np.random.random() for _ in candidates]

    def _apply_mutation(self, mutation: Dict[str, Any]) -> None:
        """Apply a mutation"""
        mutation_type = mutation.get('type')
        value = mutation.get('value')

        if mutation_type == 'step_size':
            self.geodesic_step_size = max(0.01, min(1.0, value))
        elif mutation_type == 'mutation_rate':
            self.mutation_rate = max(0.001, min(0.1, value))

    # ═══════════════════════════════════════════════════════════════════════════
    # HELPER METHODS
    # ═══════════════════════════════════════════════════════════════════════════

    def _should_express(self, gene_name: str) -> bool:
        """Check if gene should be expressed"""
        expression = self.gene_expression.get(gene_name, 1.0)
        return np.random.random() < expression

    def _calculate_gamma_impact(self, execution_time: float, result: Any) -> float:
        """Calculate decoherence impact from execution"""
        base_impact = execution_time * 0.001
        if result is None:
            base_impact *= 2
        return min(0.1, base_impact)

    def _update_memory(self, task: Task, result: Any) -> None:
        """Update memory with task result"""
        self.memory.append({
            'task_id': task.id,
            'description': task.description,
            'tool': task.tool,
            'result': str(result)[:200] if result else None,
            'timestamp': time.time(),
            'gamma_at_time': self.gamma_val,
        })

        # Keep memory bounded
        if len(self.memory) > 1000:
            self.memory = self.memory[-1000:]

    def add_task(self, task: Task) -> None:
        """Add task to queue"""
        self.task_queue.append(task)

    def set_target(self, target: np.ndarray) -> None:
        """Set optimization target"""
        self.target_position = target

    def update_ccce(
        self,
        lambda_val: float = None,
        gamma_val: float = None,
        phi_val: float = None
    ):
        """Update CCCE metrics"""
        if lambda_val is not None:
            self.lambda_val = lambda_val
        if gamma_val is not None:
            self.gamma_val = gamma_val
        if phi_val is not None:
            self.phi_val = phi_val
        self.xi_val = calculate_xi(self.lambda_val, self.gamma_val)

    def get_state(self) -> Dict[str, Any]:
        """Get current sentinel state"""
        return {
            'role': self.role,
            'pole': self.pole,
            'ccce': {
                'Lambda': self.lambda_val,
                'Gamma': self.gamma_val,
                'Phi': self.phi_val,
                'Xi': self.xi_val,
            },
            'position': self.current_position.tolist(),
            'target': self.target_position.tolist(),
            'task_queue': len(self.task_queue),
            'completed_tasks': len(self.completed_tasks),
            'memory_entries': len(self.memory),
        }
