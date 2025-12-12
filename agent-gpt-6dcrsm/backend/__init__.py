"""
6dCRSM AgentGPT Backend

Sovereign autonomous agent system with AURA/AIDEN dual-channel architecture.
"""

from .config import (
    LAMBDA_PHI, THETA_LOCK, PHI_THRESHOLD, GAMMA_FIXED,
    GOLDEN_RATIO, PLANCK_LAMBDA_BRIDGE,
    AgentConfig, CCCEConfig, LLMConfig, SandboxConfig,
    load_config, calculate_xi, check_sovereignty, phase_conjugate
)

from .agent_runtime import (
    CCCEState, CRSM6DState, AgentTask, AgentResult,
    Sentinel, AURASentinel, AIDENSentinel,
    CRSM6DAgentEngine
)

from .dna_parser import (
    parse_dna_file, parse_dna_source, organism_to_dict,
    OrganismNode, GeneNode, AgentNode, OperatorNode, ActNode
)

from .llm_connector import (
    LLMConnectorFactory, BaseLLMConnector,
    OpenAIConnector, AnthropicConnector,
    Message, MessageRole, LLMResponse, ToolCall,
    SYSTEM_PROMPT_6DCRSM, format_task_prompt
)

from .sandbox import (
    SandboxFactory, BaseSandbox, NativeSandbox, DockerSandbox,
    SandboxResult, ExecutionStatus, CodeAnalyzer
)

from .models import (
    Base, Agent, Task, MemoryEntry, TelemetryEntry,
    Session, OrganismRegistry, ToolExecutionLog, CCCEHistory,
    AgentStatus, TaskStatus, ToolType
)


__version__ = "1.0.0"
__codename__ = "6dCRSM_AgentGPT"
__author__ = "Devin Phillip Davis"

__all__ = [
    # Constants
    "LAMBDA_PHI", "THETA_LOCK", "PHI_THRESHOLD", "GAMMA_FIXED",
    "GOLDEN_RATIO", "PLANCK_LAMBDA_BRIDGE",

    # Config
    "AgentConfig", "CCCEConfig", "LLMConfig", "SandboxConfig",
    "load_config", "calculate_xi", "check_sovereignty", "phase_conjugate",

    # Runtime
    "CCCEState", "CRSM6DState", "AgentTask", "AgentResult",
    "Sentinel", "AURASentinel", "AIDENSentinel",
    "CRSM6DAgentEngine",

    # Parser
    "parse_dna_file", "parse_dna_source", "organism_to_dict",
    "OrganismNode", "GeneNode", "AgentNode", "OperatorNode", "ActNode",

    # LLM
    "LLMConnectorFactory", "BaseLLMConnector",
    "OpenAIConnector", "AnthropicConnector",
    "Message", "MessageRole", "LLMResponse", "ToolCall",
    "SYSTEM_PROMPT_6DCRSM", "format_task_prompt",

    # Sandbox
    "SandboxFactory", "BaseSandbox", "NativeSandbox", "DockerSandbox",
    "SandboxResult", "ExecutionStatus", "CodeAnalyzer",

    # Models
    "Base", "Agent", "Task", "MemoryEntry", "TelemetryEntry",
    "Session", "OrganismRegistry", "ToolExecutionLog", "CCCEHistory",
    "AgentStatus", "TaskStatus", "ToolType",
]
