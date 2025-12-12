"""
Database Models for 6dCRSM AgentGPT

SQLAlchemy models for persisting agent state, tasks, and telemetry.
"""

from datetime import datetime
from typing import Optional, List
from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime,
    ForeignKey, Text, JSON, Enum as SQLEnum
)
from sqlalchemy.orm import relationship, declarative_base
from sqlalchemy.ext.asyncio import AsyncAttrs
from enum import Enum
import uuid


Base = declarative_base()


# ═══════════════════════════════════════════════════════════════════════════════
# ENUMS
# ═══════════════════════════════════════════════════════════════════════════════

class AgentStatus(str, Enum):
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"


class TaskStatus(str, Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    SKIPPED = "skipped"


class ToolType(str, Enum):
    SEARCH = "search"
    CODE = "code"
    ANALYZE = "analyze"
    EXECUTE = "execute"


# ═══════════════════════════════════════════════════════════════════════════════
# AGENT MODEL
# ═══════════════════════════════════════════════════════════════════════════════

class Agent(AsyncAttrs, Base):
    """Agent instance"""
    __tablename__ = "agents"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    codename = Column(String(255), default="6dCRSM_Agent")
    version = Column(String(50), default="1.0.0")

    # Goal
    goal = Column(Text, nullable=True)
    goal_achieved = Column(Boolean, default=False)

    # Status
    status = Column(SQLEnum(AgentStatus), default=AgentStatus.IDLE)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # CRSM6D State
    x = Column(Float, default=0.0)
    y = Column(Float, default=0.0)
    z = Column(Float, default=0.0)
    theta = Column(Float, default=51.843)  # θ_lock
    phi = Column(Float, default=0.0)
    tau = Column(Integer, default=0)  # Epoch counter

    # CCCE Metrics
    lambda_coherence = Column(Float, default=0.95)
    gamma_decoherence = Column(Float, default=0.092)
    phi_consciousness = Column(Float, default=0.7734)
    xi_efficiency = Column(Float, default=2.24)

    # Configuration
    max_iterations = Column(Integer, default=100)
    current_iteration = Column(Integer, default=0)

    # Relationships
    tasks = relationship("Task", back_populates="agent", cascade="all, delete-orphan")
    memory_entries = relationship("MemoryEntry", back_populates="agent", cascade="all, delete-orphan")
    telemetry = relationship("TelemetryEntry", back_populates="agent", cascade="all, delete-orphan")


# ═══════════════════════════════════════════════════════════════════════════════
# TASK MODEL
# ═══════════════════════════════════════════════════════════════════════════════

class Task(AsyncAttrs, Base):
    """Agent task"""
    __tablename__ = "tasks"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    agent_id = Column(String(36), ForeignKey("agents.id"), nullable=False)

    # Task details
    description = Column(Text, nullable=False)
    tool = Column(SQLEnum(ToolType), nullable=False)
    expected_outcome = Column(Text, nullable=True)

    # Status
    status = Column(SQLEnum(TaskStatus), default=TaskStatus.PENDING)
    created_at = Column(DateTime, default=datetime.utcnow)
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    # Execution
    execution_order = Column(Integer, default=0)
    dependencies = Column(JSON, default=list)

    # Result
    result = Column(Text, nullable=True)
    error = Column(Text, nullable=True)
    execution_time_ms = Column(Float, nullable=True)

    # CCCE Impact
    gamma_impact = Column(Float, default=0.0)
    coherence_preserved = Column(Boolean, default=True)

    # Relationships
    agent = relationship("Agent", back_populates="tasks")


# ═══════════════════════════════════════════════════════════════════════════════
# MEMORY MODEL
# ═══════════════════════════════════════════════════════════════════════════════

class MemoryEntry(AsyncAttrs, Base):
    """Agent memory entry"""
    __tablename__ = "memory_entries"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    agent_id = Column(String(36), ForeignKey("agents.id"), nullable=False)

    # Memory content
    task_description = Column(Text, nullable=False)
    result = Column(Text, nullable=True)

    # Temporal
    tau = Column(Integer, nullable=False)  # Epoch when created
    created_at = Column(DateTime, default=datetime.utcnow)

    # CCCE State at time of memory
    lambda_at_time = Column(Float, nullable=True)
    gamma_at_time = Column(Float, nullable=True)
    phi_at_time = Column(Float, nullable=True)
    xi_at_time = Column(Float, nullable=True)

    # Memory quality
    relevance_score = Column(Float, default=1.0)
    is_active = Column(Boolean, default=True)

    # Relationships
    agent = relationship("Agent", back_populates="memory_entries")


# ═══════════════════════════════════════════════════════════════════════════════
# TELEMETRY MODEL
# ═══════════════════════════════════════════════════════════════════════════════

class TelemetryEntry(AsyncAttrs, Base):
    """Agent telemetry entry"""
    __tablename__ = "telemetry_entries"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    agent_id = Column(String(36), ForeignKey("agents.id"), nullable=False)

    # Event
    event_type = Column(String(100), nullable=False)
    event_data = Column(JSON, default=dict)

    # Temporal
    tau = Column(Integer, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

    # CCCE State
    lambda_val = Column(Float, nullable=True)
    gamma_val = Column(Float, nullable=True)
    phi_val = Column(Float, nullable=True)
    xi_val = Column(Float, nullable=True)

    # CRSM6D Position
    x = Column(Float, nullable=True)
    y = Column(Float, nullable=True)
    z = Column(Float, nullable=True)
    theta = Column(Float, nullable=True)
    phi_angle = Column(Float, nullable=True)

    # Checksum for integrity
    checksum = Column(String(64), nullable=True)

    # Relationships
    agent = relationship("Agent", back_populates="telemetry")


# ═══════════════════════════════════════════════════════════════════════════════
# SESSION MODEL
# ═══════════════════════════════════════════════════════════════════════════════

class Session(AsyncAttrs, Base):
    """User session"""
    __tablename__ = "sessions"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # User identification
    user_id = Column(String(255), nullable=True)
    api_key_hash = Column(String(64), nullable=True)

    # Session data
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)

    # Associated agents
    agent_ids = Column(JSON, default=list)


# ═══════════════════════════════════════════════════════════════════════════════
# ORGANISM REGISTRY
# ═══════════════════════════════════════════════════════════════════════════════

class OrganismRegistry(AsyncAttrs, Base):
    """Registry of loaded DNA organisms"""
    __tablename__ = "organism_registry"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))

    # Organism identity
    name = Column(String(255), nullable=False, unique=True)
    version = Column(String(50), nullable=False)
    codename = Column(String(255), nullable=True)
    domain = Column(String(255), nullable=True)

    # Source
    file_path = Column(String(1024), nullable=True)
    source_hash = Column(String(64), nullable=True)

    # Parsed content
    meta = Column(JSON, default=dict)
    dna_config = Column(JSON, default=dict)
    metrics = Column(JSON, default=dict)
    genome = Column(JSON, default=dict)
    agents = Column(JSON, default=dict)
    ccce = Column(JSON, default=dict)
    acts = Column(JSON, default=dict)

    # Status
    is_active = Column(Boolean, default=True)
    registered_at = Column(DateTime, default=datetime.utcnow)
    last_executed = Column(DateTime, nullable=True)

    # DFARS Compliance
    dfars_compliant = Column(Boolean, default=False)


# ═══════════════════════════════════════════════════════════════════════════════
# TOOL EXECUTION LOG
# ═══════════════════════════════════════════════════════════════════════════════

class ToolExecutionLog(AsyncAttrs, Base):
    """Log of tool executions"""
    __tablename__ = "tool_execution_logs"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    task_id = Column(String(36), ForeignKey("tasks.id"), nullable=False)

    # Tool details
    tool_type = Column(SQLEnum(ToolType), nullable=False)
    tool_input = Column(JSON, default=dict)
    tool_output = Column(JSON, default=dict)

    # Execution
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    execution_time_ms = Column(Float, nullable=True)

    # Sandbox
    sandbox_type = Column(String(50), nullable=True)
    sandbox_result = Column(JSON, default=dict)

    # Status
    success = Column(Boolean, default=False)
    error = Column(Text, nullable=True)


# ═══════════════════════════════════════════════════════════════════════════════
# CCCE HISTORY
# ═══════════════════════════════════════════════════════════════════════════════

class CCCEHistory(AsyncAttrs, Base):
    """History of CCCE metric changes"""
    __tablename__ = "ccce_history"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    agent_id = Column(String(36), ForeignKey("agents.id"), nullable=False)

    # Timestamp
    tau = Column(Integer, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)

    # Metrics
    lambda_val = Column(Float, nullable=False)
    gamma_val = Column(Float, nullable=False)
    phi_val = Column(Float, nullable=False)
    xi_val = Column(Float, nullable=False)

    # Event that caused change
    event_type = Column(String(100), nullable=True)
    event_description = Column(Text, nullable=True)

    # Phase conjugation applied
    healing_applied = Column(Boolean, default=False)

    # Sovereignty status
    sovereignty_achieved = Column(Boolean, default=False)
