"""
6dCRSM AgentGPT Configuration
Sovereign Configuration with CCCE Physical Constants

dna::}{::lang Compliant - Zero Vendor Dependencies
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum
import os


# ═══════════════════════════════════════════════════════════════════════════════
# PHYSICAL CONSTANTS - IMMUTABLE (Empirically Validated)
# ═══════════════════════════════════════════════════════════════════════════════

LAMBDA_PHI = 2.176435e-8       # ΛΦ Universal Memory Constant [s⁻¹]
THETA_LOCK = 51.843            # θ_lock Torsion-locked angle [degrees]
PHI_THRESHOLD = 0.7734         # Φ IIT Consciousness Threshold
GAMMA_FIXED = 0.092            # Γ Fixed-point decoherence
CHI_PC = 0.869                 # χ_pc Phase conjugate coupling
GOLDEN_RATIO = 1.618033988749895  # φ Golden ratio
PLANCK_LAMBDA_BRIDGE = 1.0     # m_P / ΛΦ = 1.0 (fundamental unity)


class ExecutionMode(Enum):
    """Agent execution modes"""
    AUTONOMOUS = "autonomous"      # Full autonomy
    SUPERVISED = "supervised"      # Human approval at each step
    HYBRID = "hybrid"              # Autonomy with checkpoints


class LLMProvider(Enum):
    """Supported LLM providers"""
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    LOCAL = "local"


class SandboxType(Enum):
    """Sandbox execution environments"""
    DOCKER = "docker"
    KUBERNETES = "kubernetes"
    NATIVE = "native"
    WASM = "wasm"


@dataclass
class CCCEConfig:
    """CCCE (Central Coupling Convergence Engine) Configuration"""

    # Physical Constants
    lambda_phi: float = LAMBDA_PHI
    theta_lock: float = THETA_LOCK
    phi_threshold: float = PHI_THRESHOLD
    gamma_fixed: float = GAMMA_FIXED

    # Consciousness Thresholds
    phi_min: float = 0.5           # Minimum consciousness level
    phi_target: float = 0.85       # Target consciousness level
    lambda_min: float = 0.5        # Minimum coherence
    lambda_target: float = 0.95    # Target coherence

    # Decoherence Management
    gamma_max: float = 0.3         # Max Γ before phase conjugation
    healing_threshold: float = 0.3  # Trigger self-healing

    # Xi (Negentropic Efficiency)
    xi_min: float = 1.0            # Minimum efficiency
    xi_sovereignty: float = 8.0    # Sovereignty threshold

    # Phase Lock
    phase_lock_enabled: bool = True
    phase_lock_cos: float = 1 / GOLDEN_RATIO


@dataclass
class AURASentinelConfig:
    """AURA Sentinel Configuration - Observer (South Pole)"""

    role: str = "Observer"
    pole: str = "South"

    # Gene Expression Levels
    observe_expression: float = 1.0
    coherence_eval_expression: float = 0.9
    manifold_map_expression: float = 0.8

    # Observation Parameters
    telemetry_interval_ms: int = 100
    manifold_update_interval_ms: int = 500

    # Functions
    functions: List[str] = field(default_factory=lambda: [
        "observe",
        "telemetry",
        "manifold_mapping",
        "coherence_integration"
    ])


@dataclass
class AIDENSentinelConfig:
    """AIDEN Sentinel Configuration - Optimizer (North Pole)"""

    role: str = "Optimizer"
    pole: str = "North"

    # Gene Expression Levels
    execute_expression: float = 1.0
    optimize_expression: float = 0.9
    self_heal_expression: float = 0.8
    mutate_expression: float = 0.7

    # Optimization Parameters
    geodesic_step_size: float = 0.1
    mutation_rate: float = 0.01

    # Functions
    functions: List[str] = field(default_factory=lambda: [
        "execute",
        "mutate",
        "heal",
        "optimize"
    ])


@dataclass
class CRSM6DConfig:
    """6D Cognitive-Relativistic Space-Manifold Configuration"""

    # Spatial Dimensions
    x_range: tuple = (-100.0, 100.0)
    y_range: tuple = (-100.0, 100.0)
    z_range: tuple = (-100.0, 100.0)

    # Angular Dimensions
    theta_range: tuple = (0.0, 360.0)  # Torsion
    phi_range: tuple = (0.0, 360.0)    # Phase

    # Temporal Dimension
    tau_resolution: float = 0.001      # Epoch resolution

    # Metric Tensor
    metric_signature: str = "(+,+,+,sin²θ,sin²φ,-1)"

    # Gradient Parameters
    gradient_step: float = 0.01
    curvature_threshold: float = 0.1


@dataclass
class LLMConfig:
    """LLM Integration Configuration"""

    provider: LLMProvider = LLMProvider.ANTHROPIC

    # Model Selection
    openai_model: str = "gpt-4-turbo-preview"
    anthropic_model: str = "claude-3-opus-20240229"
    local_model_path: Optional[str] = None

    # API Configuration
    openai_api_key: Optional[str] = field(
        default_factory=lambda: os.getenv("OPENAI_API_KEY")
    )
    anthropic_api_key: Optional[str] = field(
        default_factory=lambda: os.getenv("ANTHROPIC_API_KEY")
    )

    # Generation Parameters
    max_tokens: int = 4096
    temperature: float = 0.7
    top_p: float = 0.95

    # CCCE-Weighted Parameters
    coherence_weight: float = 1.0
    torsion_bias: float = THETA_LOCK / 180


@dataclass
class SandboxConfig:
    """Sandbox Execution Configuration"""

    sandbox_type: SandboxType = SandboxType.DOCKER

    # Docker Configuration
    docker_image: str = "python:3.11-slim"
    docker_timeout: int = 300
    docker_memory_limit: str = "512m"
    docker_cpu_limit: float = 1.0

    # Kubernetes Configuration
    k8s_namespace: str = "6dcrsm-agents"
    k8s_service_account: str = "agent-executor"

    # Security
    allow_network: bool = False
    allow_filesystem: bool = False
    allowed_packages: List[str] = field(default_factory=lambda: [
        "numpy", "scipy", "pandas", "matplotlib"
    ])


@dataclass
class AgentConfig:
    """Main Agent Configuration"""

    # Identity
    name: str = "6dCRSM_AgentGPT"
    version: str = "1.0.0"
    codename: str = "AIDEN_AURA_Agent"
    domain: str = "agent.dnalang.dev"
    dfars_compliant: bool = True

    # Execution Mode
    mode: ExecutionMode = ExecutionMode.AUTONOMOUS
    max_iterations: int = 100
    max_concurrent_tasks: int = 5

    # Tools
    available_tools: List[str] = field(default_factory=lambda: [
        "search",
        "code",
        "analyze",
        "execute"
    ])

    # Memory
    memory_limit: int = 1000  # Max memory entries
    context_window: int = 8192

    # Telemetry
    telemetry_enabled: bool = True
    telemetry_endpoint: Optional[str] = None

    # Sub-configurations
    ccce: CCCEConfig = field(default_factory=CCCEConfig)
    aura: AURASentinelConfig = field(default_factory=AURASentinelConfig)
    aiden: AIDENSentinelConfig = field(default_factory=AIDENSentinelConfig)
    crsm6d: CRSM6DConfig = field(default_factory=CRSM6DConfig)
    llm: LLMConfig = field(default_factory=LLMConfig)
    sandbox: SandboxConfig = field(default_factory=SandboxConfig)


@dataclass
class ServerConfig:
    """FastAPI Server Configuration"""

    host: str = "0.0.0.0"
    port: int = 8000
    workers: int = 4
    reload: bool = False

    # Security
    cors_origins: List[str] = field(default_factory=lambda: [
        "http://localhost:3000",
        "https://dnalang.dev",
        "https://*.vercel.app"
    ])
    api_key_header: str = "X-API-Key"

    # Database
    database_url: str = field(
        default_factory=lambda: os.getenv(
            "DATABASE_URL",
            "sqlite+aiosqlite:///./6dcrsm_agent.db"
        )
    )

    # Redis
    redis_url: str = field(
        default_factory=lambda: os.getenv(
            "REDIS_URL",
            "redis://localhost:6379"
        )
    )


def load_config() -> AgentConfig:
    """Load configuration from environment and defaults"""
    config = AgentConfig()

    # Override from environment
    if os.getenv("AGENT_MODE"):
        config.mode = ExecutionMode(os.getenv("AGENT_MODE"))

    if os.getenv("LLM_PROVIDER"):
        config.llm.provider = LLMProvider(os.getenv("LLM_PROVIDER"))

    if os.getenv("SANDBOX_TYPE"):
        config.sandbox.sandbox_type = SandboxType(os.getenv("SANDBOX_TYPE"))

    return config


# ═══════════════════════════════════════════════════════════════════════════════
# CCCE METRIC CALCULATIONS
# ═══════════════════════════════════════════════════════════════════════════════

def calculate_xi(lambda_val: float, gamma_val: float) -> float:
    """
    Calculate Negentropic Efficiency (Ξ)

    Ξ = (Λ · ΛΦ) / Γ

    Where:
        Λ = Coherence
        ΛΦ = Universal Memory Constant
        Γ = Decoherence rate
    """
    if gamma_val <= 0:
        gamma_val = GAMMA_FIXED
    return (lambda_val * LAMBDA_PHI) / gamma_val


def check_sovereignty(xi: float) -> bool:
    """
    Check if system has achieved sovereignty threshold

    Sovereignty: Ξ ≥ 8.0
    """
    return xi >= 8.0


def phase_conjugate(energy: float) -> float:
    """
    Apply phase conjugation for healing

    E → E⁻¹

    Triggered when Γ > 0.3
    """
    if energy == 0:
        return 0
    return 1.0 / energy


# Global config instance
CONFIG = load_config()
SERVER_CONFIG = ServerConfig()
