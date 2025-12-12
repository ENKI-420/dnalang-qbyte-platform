"""
Sandbox Execution Environment for 6dCRSM AgentGPT

Secure execution of agent-generated code with CCCE monitoring.
Sovereign implementation - no external sandboxing services.
"""

import asyncio
import os
import tempfile
import shutil
import subprocess
import json
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
from datetime import datetime, timedelta
import structlog

from .config import SandboxConfig, SandboxType, GAMMA_FIXED


logger = structlog.get_logger()


# ═══════════════════════════════════════════════════════════════════════════════
# SANDBOX RESULT
# ═══════════════════════════════════════════════════════════════════════════════

class ExecutionStatus(Enum):
    """Execution result status"""
    SUCCESS = "success"
    ERROR = "error"
    TIMEOUT = "timeout"
    SECURITY_VIOLATION = "security_violation"
    RESOURCE_EXCEEDED = "resource_exceeded"


@dataclass
class SandboxResult:
    """Result of sandbox execution"""
    status: ExecutionStatus
    stdout: str = ""
    stderr: str = ""
    return_value: Any = None
    execution_time_ms: float = 0
    memory_used_mb: float = 0

    # CCCE Metrics
    gamma_impact: float = 0.0  # Decoherence caused by execution
    coherence_preserved: bool = True


# ═══════════════════════════════════════════════════════════════════════════════
# BASE SANDBOX
# ═══════════════════════════════════════════════════════════════════════════════

class BaseSandbox:
    """Base class for sandbox implementations"""

    def __init__(self, config: SandboxConfig):
        self.config = config

    async def execute(
        self,
        code: str,
        language: str = "python",
        timeout_seconds: int = None
    ) -> SandboxResult:
        """Execute code in sandbox"""
        raise NotImplementedError

    async def cleanup(self):
        """Cleanup sandbox resources"""
        pass


# ═══════════════════════════════════════════════════════════════════════════════
# NATIVE SANDBOX (Process Isolation)
# ═══════════════════════════════════════════════════════════════════════════════

class NativeSandbox(BaseSandbox):
    """Native process-based sandbox with security restrictions"""

    FORBIDDEN_IMPORTS = {
        "os", "subprocess", "sys", "shutil", "socket",
        "http", "urllib", "requests", "ftplib", "smtplib",
        "pickle", "marshal", "ctypes", "multiprocessing"
    }

    FORBIDDEN_FUNCTIONS = {
        "exec", "eval", "compile", "open", "input",
        "__import__", "getattr", "setattr", "delattr",
        "globals", "locals", "vars"
    }

    def __init__(self, config: SandboxConfig):
        super().__init__(config)
        self.temp_dirs: List[str] = []

    def _security_check(self, code: str) -> Tuple[bool, str]:
        """Check code for security violations"""
        # Check for forbidden imports
        for imp in self.FORBIDDEN_IMPORTS:
            if f"import {imp}" in code or f"from {imp}" in code:
                return False, f"Forbidden import: {imp}"

        # Check for forbidden functions
        for func in self.FORBIDDEN_FUNCTIONS:
            if f"{func}(" in code:
                return False, f"Forbidden function: {func}"

        # Check for file operations
        if any(op in code for op in ["open(", "write(", "read("]):
            if not self.config.allow_filesystem:
                return False, "Filesystem operations not allowed"

        # Check for network operations
        if any(op in code for op in ["socket", "http", "request", "urllib"]):
            if not self.config.allow_network:
                return False, "Network operations not allowed"

        return True, ""

    def _create_wrapper(self, code: str) -> str:
        """Create a safe execution wrapper"""
        wrapper = '''
import sys
import json
import traceback

# Restricted builtins
safe_builtins = {
    'abs': abs, 'all': all, 'any': any, 'ascii': ascii,
    'bin': bin, 'bool': bool, 'bytearray': bytearray,
    'bytes': bytes, 'callable': callable, 'chr': chr,
    'complex': complex, 'dict': dict, 'divmod': divmod,
    'enumerate': enumerate, 'filter': filter, 'float': float,
    'format': format, 'frozenset': frozenset, 'hash': hash,
    'hex': hex, 'id': id, 'int': int, 'isinstance': isinstance,
    'issubclass': issubclass, 'iter': iter, 'len': len,
    'list': list, 'map': map, 'max': max, 'min': min,
    'next': next, 'object': object, 'oct': oct, 'ord': ord,
    'pow': pow, 'print': print, 'range': range, 'repr': repr,
    'reversed': reversed, 'round': round, 'set': set,
    'slice': slice, 'sorted': sorted, 'str': str, 'sum': sum,
    'tuple': tuple, 'type': type, 'zip': zip,
    'True': True, 'False': False, 'None': None
}

# Safe math module
import math
safe_builtins['math'] = math

# Safe JSON
safe_builtins['json'] = json

def execute_sandboxed():
    try:
        # Create restricted globals
        restricted_globals = {'__builtins__': safe_builtins}
        restricted_locals = {}

        # Execute user code
        exec("""
''' + code.replace('"""', '\\"\\"\\"') + '''
""", restricted_globals, restricted_locals)

        # Return result if 'result' variable exists
        result = restricted_locals.get('result', None)
        print(json.dumps({"success": True, "result": str(result) if result else None}))

    except Exception as e:
        print(json.dumps({
            "success": False,
            "error": str(e),
            "traceback": traceback.format_exc()
        }))

if __name__ == "__main__":
    execute_sandboxed()
'''
        return wrapper

    async def execute(
        self,
        code: str,
        language: str = "python",
        timeout_seconds: int = None
    ) -> SandboxResult:
        """Execute code in native sandbox"""
        start_time = datetime.now()
        timeout = timeout_seconds or self.config.docker_timeout

        # Security check
        is_safe, violation_msg = self._security_check(code)
        if not is_safe:
            return SandboxResult(
                status=ExecutionStatus.SECURITY_VIOLATION,
                stderr=violation_msg,
                gamma_impact=0.5,  # Security violations cause decoherence
                coherence_preserved=False
            )

        # Create temp directory
        temp_dir = tempfile.mkdtemp(prefix="6dcrsm_sandbox_")
        self.temp_dirs.append(temp_dir)

        try:
            # Write wrapper script
            script_path = os.path.join(temp_dir, "sandbox_exec.py")
            wrapper_code = self._create_wrapper(code)

            with open(script_path, 'w') as f:
                f.write(wrapper_code)

            # Execute with resource limits
            process = await asyncio.create_subprocess_exec(
                "python3", script_path,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=temp_dir
            )

            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=timeout
                )
            except asyncio.TimeoutError:
                process.kill()
                return SandboxResult(
                    status=ExecutionStatus.TIMEOUT,
                    stderr=f"Execution timed out after {timeout} seconds",
                    execution_time_ms=timeout * 1000,
                    gamma_impact=0.3,
                    coherence_preserved=False
                )

            # Parse result
            execution_time = (datetime.now() - start_time).total_seconds() * 1000
            stdout_str = stdout.decode('utf-8', errors='replace')
            stderr_str = stderr.decode('utf-8', errors='replace')

            # Try to parse JSON result
            return_value = None
            try:
                result_json = json.loads(stdout_str.strip().split('\n')[-1])
                if result_json.get('success'):
                    return_value = result_json.get('result')
                    return SandboxResult(
                        status=ExecutionStatus.SUCCESS,
                        stdout=stdout_str,
                        stderr=stderr_str,
                        return_value=return_value,
                        execution_time_ms=execution_time,
                        gamma_impact=GAMMA_FIXED,  # Normal decoherence
                        coherence_preserved=True
                    )
                else:
                    return SandboxResult(
                        status=ExecutionStatus.ERROR,
                        stdout=stdout_str,
                        stderr=result_json.get('error', stderr_str),
                        execution_time_ms=execution_time,
                        gamma_impact=0.2,
                        coherence_preserved=False
                    )
            except json.JSONDecodeError:
                # Non-JSON output
                if process.returncode == 0:
                    return SandboxResult(
                        status=ExecutionStatus.SUCCESS,
                        stdout=stdout_str,
                        stderr=stderr_str,
                        execution_time_ms=execution_time,
                        gamma_impact=GAMMA_FIXED,
                        coherence_preserved=True
                    )
                else:
                    return SandboxResult(
                        status=ExecutionStatus.ERROR,
                        stdout=stdout_str,
                        stderr=stderr_str,
                        execution_time_ms=execution_time,
                        gamma_impact=0.2,
                        coherence_preserved=False
                    )

        except Exception as e:
            logger.error("Sandbox execution failed", error=str(e))
            return SandboxResult(
                status=ExecutionStatus.ERROR,
                stderr=str(e),
                gamma_impact=0.4,
                coherence_preserved=False
            )

        finally:
            # Cleanup
            try:
                shutil.rmtree(temp_dir)
                self.temp_dirs.remove(temp_dir)
            except Exception:
                pass

    async def cleanup(self):
        """Cleanup all temp directories"""
        for temp_dir in self.temp_dirs:
            try:
                shutil.rmtree(temp_dir)
            except Exception:
                pass
        self.temp_dirs.clear()


# ═══════════════════════════════════════════════════════════════════════════════
# DOCKER SANDBOX
# ═══════════════════════════════════════════════════════════════════════════════

class DockerSandbox(BaseSandbox):
    """Docker-based sandbox for isolated execution"""

    def __init__(self, config: SandboxConfig):
        super().__init__(config)
        self.container_ids: List[str] = []

    async def execute(
        self,
        code: str,
        language: str = "python",
        timeout_seconds: int = None
    ) -> SandboxResult:
        """Execute code in Docker container"""
        start_time = datetime.now()
        timeout = timeout_seconds or self.config.docker_timeout

        try:
            # Create temp file with code
            with tempfile.NamedTemporaryFile(
                mode='w', suffix='.py', delete=False
            ) as f:
                f.write(code)
                code_file = f.name

            # Build docker command
            docker_cmd = [
                "docker", "run",
                "--rm",
                "--network", "none" if not self.config.allow_network else "bridge",
                "--memory", self.config.docker_memory_limit,
                "--cpus", str(self.config.docker_cpu_limit),
                "--read-only",
                "-v", f"{code_file}:/code/script.py:ro",
                self.config.docker_image,
                "python3", "/code/script.py"
            ]

            # Execute
            process = await asyncio.create_subprocess_exec(
                *docker_cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )

            try:
                stdout, stderr = await asyncio.wait_for(
                    process.communicate(),
                    timeout=timeout
                )
            except asyncio.TimeoutError:
                process.kill()
                return SandboxResult(
                    status=ExecutionStatus.TIMEOUT,
                    stderr=f"Docker execution timed out after {timeout} seconds",
                    execution_time_ms=timeout * 1000,
                    gamma_impact=0.3,
                    coherence_preserved=False
                )

            execution_time = (datetime.now() - start_time).total_seconds() * 1000

            if process.returncode == 0:
                return SandboxResult(
                    status=ExecutionStatus.SUCCESS,
                    stdout=stdout.decode('utf-8', errors='replace'),
                    stderr=stderr.decode('utf-8', errors='replace'),
                    execution_time_ms=execution_time,
                    gamma_impact=GAMMA_FIXED,
                    coherence_preserved=True
                )
            else:
                return SandboxResult(
                    status=ExecutionStatus.ERROR,
                    stdout=stdout.decode('utf-8', errors='replace'),
                    stderr=stderr.decode('utf-8', errors='replace'),
                    execution_time_ms=execution_time,
                    gamma_impact=0.2,
                    coherence_preserved=False
                )

        except Exception as e:
            logger.error("Docker sandbox execution failed", error=str(e))
            return SandboxResult(
                status=ExecutionStatus.ERROR,
                stderr=str(e),
                gamma_impact=0.4,
                coherence_preserved=False
            )

        finally:
            # Cleanup temp file
            try:
                os.unlink(code_file)
            except Exception:
                pass


# ═══════════════════════════════════════════════════════════════════════════════
# SANDBOX FACTORY
# ═══════════════════════════════════════════════════════════════════════════════

class SandboxFactory:
    """Factory for creating sandbox instances"""

    @staticmethod
    def create(config: SandboxConfig) -> BaseSandbox:
        """Create a sandbox based on configuration"""
        if config.sandbox_type == SandboxType.NATIVE:
            return NativeSandbox(config)
        elif config.sandbox_type == SandboxType.DOCKER:
            return DockerSandbox(config)
        elif config.sandbox_type == SandboxType.KUBERNETES:
            raise NotImplementedError("Kubernetes sandbox not yet implemented")
        elif config.sandbox_type == SandboxType.WASM:
            raise NotImplementedError("WASM sandbox not yet implemented")
        else:
            # Default to native
            return NativeSandbox(config)


# ═══════════════════════════════════════════════════════════════════════════════
# CODE ANALYSIS
# ═══════════════════════════════════════════════════════════════════════════════

class CodeAnalyzer:
    """Analyze code before execution"""

    @staticmethod
    def estimate_complexity(code: str) -> float:
        """Estimate code complexity (0-1 scale)"""
        # Simple heuristics
        lines = code.split('\n')
        non_empty_lines = [l for l in lines if l.strip()]

        # Factors
        line_count = len(non_empty_lines)
        loop_count = sum(1 for l in lines if 'for ' in l or 'while ' in l)
        function_count = sum(1 for l in lines if 'def ' in l)
        class_count = sum(1 for l in lines if 'class ' in l)
        import_count = sum(1 for l in lines if 'import ' in l)

        # Calculate complexity
        complexity = (
            line_count * 0.01 +
            loop_count * 0.1 +
            function_count * 0.05 +
            class_count * 0.1 +
            import_count * 0.02
        )

        return min(1.0, complexity)

    @staticmethod
    def estimate_resource_usage(code: str) -> Dict[str, float]:
        """Estimate resource usage"""
        complexity = CodeAnalyzer.estimate_complexity(code)

        return {
            "estimated_time_ms": complexity * 5000,
            "estimated_memory_mb": 50 + complexity * 200,
            "estimated_gamma_impact": GAMMA_FIXED + complexity * 0.1
        }
