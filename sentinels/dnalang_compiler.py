#!/usr/bin/env python3
"""
DNA-Lang Executable Compiler
============================

Sovereign DNA-Lang compiler that transforms .dna organism files into
executable Python modules with full CCCE integration.

The compiler implements a multi-stage pipeline:

1. LEXER: Tokenize .dna source into DNA tokens
2. PARSER: Build Abstract Syntax Tree (AST) from tokens
3. SEMANTIC: Validate organism structure and type-check
4. CODEGEN: Generate executable Python with CCCE hooks
5. OPTIMIZE: Apply negentropic optimization passes
6. EMIT: Output compiled module with telemetry

Language Constructs:
--------------------
- ORGANISM: Top-level container (one per file)
- META: Metadata block (version, genesis, domain, dfars)
- DNA: Core identity (universal_constant, purpose, evolution_strategy)
- METRICS: CCCE metrics (lambda, gamma, phi_iit, xi)
- GENOME: Collection of GENE definitions
- GENE: Named expression unit with trigger and action
- AGENTS: AURA/AIDEN configuration
- CCCE: Coupling engine configuration
- ACT: Executable action block
- PHENOTYPE: Runtime behavior patterns
- LIFECYCLE: Autopoietic hooks

DFARS: 15.6 Compliant
Domain: dna::}{::lang / AURA-AIDEN / Z3braOS
Version: 1.0.0-COMPILER
"""

import re
import ast
import sys
import os
import hashlib
import time
import json
import textwrap
from dataclasses import dataclass, field
from typing import Dict, List, Tuple, Optional, Any, Union, Callable
from enum import Enum, auto
from pathlib import Path
import threading

# =============================================================================
# SOVEREIGN CONSTANTS (IMMUTABLE)
# =============================================================================

LAMBDA_PHI = 2.176435e-8        # Universal Memory Constant [s^-1]
THETA_LOCK = 51.843             # Torsion-locked angle [degrees]
PHI_THRESHOLD = 0.7734          # IIT Consciousness Threshold
GAMMA_FIXED = 0.092             # Fixed-point decoherence
CHI_PC = 0.869                  # Phase conjugate coupling
GOLDEN_RATIO = 1.618033988749895  # phi


# =============================================================================
# TOKEN DEFINITIONS
# =============================================================================

class TokenType(Enum):
    """DNA-Lang token types"""
    # Keywords
    ORGANISM = auto()
    META = auto()
    DNA = auto()
    METRICS = auto()
    GENOME = auto()
    GENE = auto()
    AGENTS = auto()
    AURA = auto()
    AIDEN = auto()
    CCCE = auto()
    ACT = auto()
    PHENOTYPE = auto()
    LIFECYCLE = auto()
    MUTATIONS = auto()

    # Structural
    LBRACE = auto()
    RBRACE = auto()
    LPAREN = auto()
    RPAREN = auto()
    LBRACKET = auto()
    RBRACKET = auto()
    COLON = auto()
    SEMICOLON = auto()
    COMMA = auto()
    DOT = auto()
    ARROW = auto()
    PIPE = auto()

    # Operators
    ASSIGN = auto()
    PLUS = auto()
    MINUS = auto()
    STAR = auto()
    SLASH = auto()
    PERCENT = auto()
    CARET = auto()
    EQUALS = auto()
    NOT_EQUALS = auto()
    LT = auto()
    GT = auto()
    LTE = auto()
    GTE = auto()
    AND = auto()
    OR = auto()
    NOT = auto()

    # Literals
    IDENTIFIER = auto()
    STRING = auto()
    NUMBER = auto()
    FLOAT = auto()
    BOOLEAN = auto()

    # Special
    COMMENT = auto()
    NEWLINE = auto()
    WHITESPACE = auto()
    EOF = auto()

    # DNA-specific
    HELIX = auto()
    BOND = auto()
    TWIST = auto()
    FOLD = auto()
    SPLICE = auto()
    TELEMETRY = auto()
    EMIT = auto()


@dataclass
class Token:
    """A token in the DNA-Lang source"""
    type: TokenType
    value: str
    line: int
    column: int

    def __repr__(self):
        return f"Token({self.type.name}, {self.value!r}, {self.line}:{self.column})"


# =============================================================================
# LEXER
# =============================================================================

class DNALexer:
    """Tokenizer for DNA-Lang source code"""

    KEYWORDS = {
        'ORGANISM': TokenType.ORGANISM,
        'META': TokenType.META,
        'DNA': TokenType.DNA,
        'METRICS': TokenType.METRICS,
        'GENOME': TokenType.GENOME,
        'GENE': TokenType.GENE,
        'AGENTS': TokenType.AGENTS,
        'AURA': TokenType.AURA,
        'AIDEN': TokenType.AIDEN,
        'CCCE': TokenType.CCCE,
        'ACT': TokenType.ACT,
        'PHENOTYPE': TokenType.PHENOTYPE,
        'LIFECYCLE': TokenType.LIFECYCLE,
        'MUTATIONS': TokenType.MUTATIONS,
        'helix': TokenType.HELIX,
        'bond': TokenType.BOND,
        'twist': TokenType.TWIST,
        'fold': TokenType.FOLD,
        'splice': TokenType.SPLICE,
        'telemetry': TokenType.TELEMETRY,
        'emit': TokenType.EMIT,
        'true': TokenType.BOOLEAN,
        'false': TokenType.BOOLEAN,
        'True': TokenType.BOOLEAN,
        'False': TokenType.BOOLEAN,
        'and': TokenType.AND,
        'or': TokenType.OR,
        'not': TokenType.NOT,
    }

    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens: List[Token] = []

    def tokenize(self) -> List[Token]:
        """Tokenize the entire source"""
        while self.pos < len(self.source):
            self._skip_whitespace()
            if self.pos >= len(self.source):
                break

            token = self._next_token()
            if token and token.type not in (TokenType.WHITESPACE, TokenType.COMMENT):
                self.tokens.append(token)

        self.tokens.append(Token(TokenType.EOF, '', self.line, self.column))
        return self.tokens

    def _current(self) -> str:
        if self.pos >= len(self.source):
            return ''
        return self.source[self.pos]

    def _peek(self, offset: int = 1) -> str:
        pos = self.pos + offset
        if pos >= len(self.source):
            return ''
        return self.source[pos]

    def _advance(self) -> str:
        char = self._current()
        self.pos += 1
        if char == '\n':
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return char

    def _skip_whitespace(self):
        while self.pos < len(self.source) and self._current() in ' \t\r':
            self._advance()

    def _next_token(self) -> Optional[Token]:
        start_line = self.line
        start_col = self.column
        char = self._current()

        # Newline
        if char == '\n':
            self._advance()
            return Token(TokenType.NEWLINE, '\n', start_line, start_col)

        # Comments
        if char == '#':
            value = ''
            while self._current() and self._current() != '\n':
                value += self._advance()
            return Token(TokenType.COMMENT, value, start_line, start_col)

        if char == '/' and self._peek() == '/':
            value = ''
            while self._current() and self._current() != '\n':
                value += self._advance()
            return Token(TokenType.COMMENT, value, start_line, start_col)

        # Multi-line comments
        if char == '/' and self._peek() == '*':
            value = self._advance() + self._advance()
            while not (self._current() == '*' and self._peek() == '/'):
                if not self._current():
                    break
                value += self._advance()
            value += self._advance() + self._advance()
            return Token(TokenType.COMMENT, value, start_line, start_col)

        # Strings
        if char in '"\'':
            return self._read_string(char, start_line, start_col)

        # Numbers
        if char.isdigit() or (char == '.' and self._peek().isdigit()):
            return self._read_number(start_line, start_col)

        # Identifiers and keywords
        if char.isalpha() or char == '_':
            return self._read_identifier(start_line, start_col)

        # Operators and punctuation
        return self._read_operator(start_line, start_col)

    def _read_string(self, quote: str, line: int, col: int) -> Token:
        self._advance()  # opening quote
        value = ''
        while self._current() and self._current() != quote:
            if self._current() == '\\':
                self._advance()
                escape = self._advance()
                escape_map = {'n': '\n', 't': '\t', 'r': '\r', '\\': '\\', '"': '"', "'": "'"}
                value += escape_map.get(escape, escape)
            else:
                value += self._advance()
        self._advance()  # closing quote
        return Token(TokenType.STRING, value, line, col)

    def _read_number(self, line: int, col: int) -> Token:
        value = ''
        has_dot = False
        has_exp = False

        while self._current():
            char = self._current()
            if char.isdigit():
                value += self._advance()
            elif char == '.' and not has_dot:
                has_dot = True
                value += self._advance()
            elif char in 'eE' and not has_exp:
                has_exp = True
                has_dot = True  # Exponent implies float
                value += self._advance()
                if self._current() in '+-':
                    value += self._advance()
            else:
                break

        if has_dot or has_exp:
            return Token(TokenType.FLOAT, value, line, col)
        return Token(TokenType.NUMBER, value, line, col)

    def _read_identifier(self, line: int, col: int) -> Token:
        value = ''
        while self._current() and (self._current().isalnum() or self._current() == '_'):
            value += self._advance()

        token_type = self.KEYWORDS.get(value, TokenType.IDENTIFIER)
        return Token(token_type, value, line, col)

    def _read_operator(self, line: int, col: int) -> Token:
        char = self._advance()

        # Two-character operators
        two_char = char + self._current()
        operators = {
            '->': TokenType.ARROW,
            '==': TokenType.EQUALS,
            '!=': TokenType.NOT_EQUALS,
            '<=': TokenType.LTE,
            '>=': TokenType.GTE,
            '&&': TokenType.AND,
            '||': TokenType.OR,
            '::': TokenType.COLON,  # Double colon
        }
        if two_char in operators:
            self._advance()
            return Token(operators[two_char], two_char, line, col)

        # Single character operators
        single = {
            '{': TokenType.LBRACE,
            '}': TokenType.RBRACE,
            '(': TokenType.LPAREN,
            ')': TokenType.RPAREN,
            '[': TokenType.LBRACKET,
            ']': TokenType.RBRACKET,
            ':': TokenType.COLON,
            ';': TokenType.SEMICOLON,
            ',': TokenType.COMMA,
            '.': TokenType.DOT,
            '|': TokenType.PIPE,
            '=': TokenType.ASSIGN,
            '+': TokenType.PLUS,
            '-': TokenType.MINUS,
            '*': TokenType.STAR,
            '/': TokenType.SLASH,
            '%': TokenType.PERCENT,
            '^': TokenType.CARET,
            '<': TokenType.LT,
            '>': TokenType.GT,
        }
        return Token(single.get(char, TokenType.IDENTIFIER), char, line, col)


# =============================================================================
# AST NODES
# =============================================================================

@dataclass
class ASTNode:
    """Base class for AST nodes"""
    line: int = 0
    column: int = 0


@dataclass
class OrganismNode(ASTNode):
    """ORGANISM declaration"""
    name: str = ''
    meta: Optional['MetaNode'] = None
    dna: Optional['DNABlockNode'] = None
    metrics: Optional['MetricsNode'] = None
    genome: Optional['GenomeNode'] = None
    agents: Optional['AgentsNode'] = None
    ccce: Optional['CCCENode'] = None
    phenotype: Optional['PhenotypeNode'] = None
    lifecycle: Optional['LifecycleNode'] = None
    acts: List['ActNode'] = field(default_factory=list)


@dataclass
class MetaNode(ASTNode):
    """META block"""
    entries: Dict[str, Any] = field(default_factory=dict)


@dataclass
class DNABlockNode(ASTNode):
    """DNA block"""
    universal_constant: str = 'LAMBDA_PHI'
    purpose: str = ''
    evolution_strategy: str = ''
    entries: Dict[str, Any] = field(default_factory=dict)


@dataclass
class MetricsNode(ASTNode):
    """METRICS block"""
    lambda_val: float = 0.95
    gamma: float = 0.092
    phi_iit: float = 0.7734
    xi: float = 0.0
    entries: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GeneNode(ASTNode):
    """GENE definition"""
    name: str = ''
    expression: float = 1.0
    coupling: str = 'BOTH'
    trigger: str = ''
    action: str = ''
    entries: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GenomeNode(ASTNode):
    """GENOME block containing genes"""
    genes: List[GeneNode] = field(default_factory=list)


@dataclass
class AgentNode(ASTNode):
    """Single agent (AURA or AIDEN)"""
    name: str = ''
    role: str = ''
    focus: str = ''
    entries: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AgentsNode(ASTNode):
    """AGENTS block"""
    aura: Optional[AgentNode] = None
    aiden: Optional[AgentNode] = None


@dataclass
class CCCENode(ASTNode):
    """CCCE block"""
    xi_coupling: str = ''
    efficiency: float = 1.0
    theta: float = 51.843
    phase_lock: bool = True
    entries: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ActNode(ASTNode):
    """ACT (action) block"""
    name: str = ''
    parameters: List[str] = field(default_factory=list)
    body: str = ''


@dataclass
class PhenotypeNode(ASTNode):
    """PHENOTYPE block"""
    entries: Dict[str, Any] = field(default_factory=dict)


@dataclass
class LifecycleNode(ASTNode):
    """LIFECYCLE block"""
    on_genesis: str = ''
    on_mutation: str = ''
    on_termination: str = ''
    entries: Dict[str, Any] = field(default_factory=dict)


# =============================================================================
# PARSER
# =============================================================================

class DNAParser:
    """Parser for DNA-Lang source"""

    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
        self.errors: List[str] = []

    def parse(self) -> Optional[OrganismNode]:
        """Parse tokens into AST"""
        self._skip_newlines()

        if self._current().type != TokenType.ORGANISM:
            self._error("Expected ORGANISM declaration")
            return None

        return self._parse_organism()

    def _current(self) -> Token:
        if self.pos >= len(self.tokens):
            return Token(TokenType.EOF, '', 0, 0)
        return self.tokens[self.pos]

    def _peek(self, offset: int = 1) -> Token:
        pos = self.pos + offset
        if pos >= len(self.tokens):
            return Token(TokenType.EOF, '', 0, 0)
        return self.tokens[pos]

    def _advance(self) -> Token:
        token = self._current()
        self.pos += 1
        return token

    def _skip_newlines(self):
        while self._current().type == TokenType.NEWLINE:
            self._advance()

    def _expect(self, token_type: TokenType) -> Optional[Token]:
        if self._current().type != token_type:
            self._error(f"Expected {token_type.name}, got {self._current().type.name}")
            return None
        return self._advance()

    def _error(self, message: str):
        token = self._current()
        self.errors.append(f"Line {token.line}, Col {token.column}: {message}")

    def _parse_organism(self) -> OrganismNode:
        """Parse ORGANISM declaration"""
        self._advance()  # consume ORGANISM
        name_token = self._expect(TokenType.IDENTIFIER)
        name = name_token.value if name_token else 'Unknown'

        self._skip_newlines()
        self._expect(TokenType.LBRACE)
        self._skip_newlines()

        organism = OrganismNode(name=name)

        while self._current().type != TokenType.RBRACE and self._current().type != TokenType.EOF:
            self._skip_newlines()
            token = self._current()

            if token.type == TokenType.META:
                organism.meta = self._parse_meta()
            elif token.type == TokenType.DNA:
                organism.dna = self._parse_dna_block()
            elif token.type == TokenType.METRICS:
                organism.metrics = self._parse_metrics()
            elif token.type == TokenType.GENOME:
                organism.genome = self._parse_genome()
            elif token.type == TokenType.AGENTS:
                organism.agents = self._parse_agents()
            elif token.type == TokenType.CCCE:
                organism.ccce = self._parse_ccce()
            elif token.type == TokenType.PHENOTYPE:
                organism.phenotype = self._parse_phenotype()
            elif token.type == TokenType.LIFECYCLE:
                organism.lifecycle = self._parse_lifecycle()
            elif token.type == TokenType.ACT:
                organism.acts.append(self._parse_act())
            elif token.type == TokenType.RBRACE:
                break
            else:
                self._advance()  # skip unknown

            self._skip_newlines()

        self._expect(TokenType.RBRACE)
        return organism

    def _parse_block_entries(self) -> Dict[str, Any]:
        """Parse key: value entries within a block"""
        entries = {}
        self._expect(TokenType.LBRACE)
        self._skip_newlines()

        while self._current().type not in (TokenType.RBRACE, TokenType.EOF):
            self._skip_newlines()

            if self._current().type == TokenType.RBRACE:
                break

            # Check for nested blocks (GENE, AURA, AIDEN, etc.)
            if self._current().type in (TokenType.GENE, TokenType.AURA, TokenType.AIDEN,
                                        TokenType.MUTATIONS, TokenType.GENOME):
                break

            if self._current().type == TokenType.IDENTIFIER:
                key = self._advance().value

                if self._current().type == TokenType.COLON:
                    self._advance()

                value = self._parse_value()
                entries[key] = value
            else:
                self._advance()

            self._skip_newlines()

        return entries

    def _parse_value(self) -> Any:
        """Parse a value (string, number, identifier, etc.)"""
        token = self._current()

        if token.type == TokenType.STRING:
            self._advance()
            return token.value
        elif token.type == TokenType.NUMBER:
            self._advance()
            return int(token.value)
        elif token.type == TokenType.FLOAT:
            self._advance()
            return float(token.value)
        elif token.type == TokenType.BOOLEAN:
            self._advance()
            return token.value.lower() == 'true'
        elif token.type == TokenType.IDENTIFIER:
            self._advance()
            return token.value
        elif token.type == TokenType.LBRACKET:
            return self._parse_list()
        elif token.type == TokenType.LBRACE:
            return self._parse_block_entries()
        else:
            self._advance()
            return None

    def _parse_list(self) -> List[Any]:
        """Parse a list [...] """
        self._expect(TokenType.LBRACKET)
        items = []

        while self._current().type != TokenType.RBRACKET and self._current().type != TokenType.EOF:
            self._skip_newlines()
            items.append(self._parse_value())
            if self._current().type == TokenType.COMMA:
                self._advance()
            self._skip_newlines()

        self._expect(TokenType.RBRACKET)
        return items

    def _parse_meta(self) -> MetaNode:
        """Parse META block"""
        self._advance()  # consume META
        self._skip_newlines()
        entries = self._parse_block_entries()
        self._expect(TokenType.RBRACE)
        return MetaNode(entries=entries)

    def _parse_dna_block(self) -> DNABlockNode:
        """Parse DNA block"""
        self._advance()  # consume DNA
        self._skip_newlines()
        entries = self._parse_block_entries()
        self._expect(TokenType.RBRACE)

        node = DNABlockNode(entries=entries)
        node.universal_constant = entries.get('universal_constant', 'LAMBDA_PHI')
        node.purpose = entries.get('purpose', '')
        node.evolution_strategy = entries.get('evolution_strategy', '')
        return node

    def _parse_metrics(self) -> MetricsNode:
        """Parse METRICS block"""
        self._advance()  # consume METRICS
        self._skip_newlines()
        entries = self._parse_block_entries()
        self._expect(TokenType.RBRACE)

        node = MetricsNode(entries=entries)
        node.lambda_val = float(entries.get('lambda', 0.95))
        node.gamma = float(entries.get('gamma', 0.092))
        node.phi_iit = float(entries.get('phi_iit', 0.7734))
        node.xi = float(entries.get('xi', 0.0))
        return node

    def _parse_genome(self) -> GenomeNode:
        """Parse GENOME block"""
        self._advance()  # consume GENOME
        self._skip_newlines()
        self._expect(TokenType.LBRACE)
        self._skip_newlines()

        genes = []
        while self._current().type == TokenType.GENE:
            genes.append(self._parse_gene())
            self._skip_newlines()

        self._expect(TokenType.RBRACE)
        return GenomeNode(genes=genes)

    def _parse_gene(self) -> GeneNode:
        """Parse GENE definition"""
        self._advance()  # consume GENE
        name = self._expect(TokenType.IDENTIFIER)
        gene_name = name.value if name else 'UnknownGene'

        self._skip_newlines()
        entries = self._parse_block_entries()
        self._expect(TokenType.RBRACE)

        node = GeneNode(name=gene_name, entries=entries)
        node.expression = float(entries.get('expression', 1.0))
        node.coupling = entries.get('coupling', 'BOTH')
        node.trigger = entries.get('trigger', '')
        node.action = entries.get('action', '')
        return node

    def _parse_agents(self) -> AgentsNode:
        """Parse AGENTS block"""
        self._advance()  # consume AGENTS
        self._skip_newlines()
        self._expect(TokenType.LBRACE)
        self._skip_newlines()

        agents = AgentsNode()

        while self._current().type in (TokenType.AURA, TokenType.AIDEN):
            agent_type = self._advance()
            self._skip_newlines()
            if self._current().type == TokenType.COLON:
                self._advance()
            self._skip_newlines()

            entries = {}
            if self._current().type == TokenType.LBRACE:
                entries = self._parse_block_entries()
                self._expect(TokenType.RBRACE)

            agent = AgentNode(
                name=agent_type.value,
                entries=entries,
                role=entries.get('role', ''),
                focus=entries.get('focus', '')
            )

            if agent_type.type == TokenType.AURA:
                agents.aura = agent
            else:
                agents.aiden = agent

            self._skip_newlines()

        self._expect(TokenType.RBRACE)
        return agents

    def _parse_ccce(self) -> CCCENode:
        """Parse CCCE block"""
        self._advance()  # consume CCCE
        self._skip_newlines()
        entries = self._parse_block_entries()
        self._expect(TokenType.RBRACE)

        node = CCCENode(entries=entries)
        node.xi_coupling = entries.get('xi_coupling', '')
        node.efficiency = float(entries.get('efficiency', 1.0))
        node.theta = float(entries.get('theta', 51.843))
        node.phase_lock = entries.get('phase_lock', True)
        return node

    def _parse_phenotype(self) -> PhenotypeNode:
        """Parse PHENOTYPE block"""
        self._advance()  # consume PHENOTYPE
        self._skip_newlines()
        entries = self._parse_block_entries()
        self._expect(TokenType.RBRACE)
        return PhenotypeNode(entries=entries)

    def _parse_lifecycle(self) -> LifecycleNode:
        """Parse LIFECYCLE block"""
        self._advance()  # consume LIFECYCLE
        self._skip_newlines()
        entries = self._parse_block_entries()
        self._expect(TokenType.RBRACE)

        node = LifecycleNode(entries=entries)
        node.on_genesis = entries.get('on_genesis', '')
        node.on_mutation = entries.get('on_mutation', '')
        node.on_termination = entries.get('on_termination', '')
        return node

    def _parse_act(self) -> ActNode:
        """Parse ACT block"""
        self._advance()  # consume ACT
        name = self._expect(TokenType.IDENTIFIER)
        act_name = name.value if name else 'unknown_act'

        # Parse parameters
        params = []
        if self._current().type == TokenType.LPAREN:
            self._advance()
            while self._current().type != TokenType.RPAREN and self._current().type != TokenType.EOF:
                if self._current().type == TokenType.IDENTIFIER:
                    params.append(self._advance().value)
                if self._current().type == TokenType.COMMA:
                    self._advance()
            self._expect(TokenType.RPAREN)

        self._skip_newlines()
        self._expect(TokenType.LBRACE)

        # Collect body as raw text (simplified)
        body_tokens = []
        brace_depth = 1
        while brace_depth > 0 and self._current().type != TokenType.EOF:
            token = self._advance()
            if token.type == TokenType.LBRACE:
                brace_depth += 1
            elif token.type == TokenType.RBRACE:
                brace_depth -= 1
            if brace_depth > 0:
                body_tokens.append(token.value)

        body = ' '.join(body_tokens)

        return ActNode(name=act_name, parameters=params, body=body)


# =============================================================================
# SEMANTIC ANALYZER
# =============================================================================

class SemanticAnalyzer:
    """Validates and enriches the AST"""

    def __init__(self, ast: OrganismNode):
        self.ast = ast
        self.errors: List[str] = []
        self.warnings: List[str] = []

    def analyze(self) -> bool:
        """Run semantic analysis"""
        self._validate_organism()
        self._validate_metrics()
        self._validate_genes()
        self._validate_ccce()
        return len(self.errors) == 0

    def _validate_organism(self):
        """Validate organism structure"""
        if not self.ast.name:
            self.errors.append("ORGANISM must have a name")

        if not self.ast.genome or not self.ast.genome.genes:
            self.warnings.append("ORGANISM has no GENOME/GENE definitions")

    def _validate_metrics(self):
        """Validate CCCE metrics"""
        if self.ast.metrics:
            m = self.ast.metrics
            if m.lambda_val < 0 or m.lambda_val > 1:
                self.errors.append(f"Lambda must be in [0, 1], got {m.lambda_val}")
            if m.gamma < 0:
                self.errors.append(f"Gamma must be non-negative, got {m.gamma}")
            if m.phi_iit < 0:
                self.warnings.append(f"Phi_IIT is typically positive, got {m.phi_iit}")

    def _validate_genes(self):
        """Validate gene definitions"""
        if not self.ast.genome:
            return

        gene_names = set()
        for gene in self.ast.genome.genes:
            if gene.name in gene_names:
                self.errors.append(f"Duplicate GENE name: {gene.name}")
            gene_names.add(gene.name)

            if gene.expression < 0 or gene.expression > 1:
                self.warnings.append(f"GENE {gene.name} expression {gene.expression} outside [0, 1]")

            if gene.coupling not in ('AURA', 'AIDEN', 'BOTH'):
                self.warnings.append(f"GENE {gene.name} has unknown coupling: {gene.coupling}")

    def _validate_ccce(self):
        """Validate CCCE configuration"""
        if self.ast.ccce:
            c = self.ast.ccce
            if c.theta != THETA_LOCK:
                self.warnings.append(f"CCCE theta {c.theta} differs from THETA_LOCK {THETA_LOCK}")


# =============================================================================
# CODE GENERATOR
# =============================================================================

class CodeGenerator:
    """Generates executable Python from AST"""

    def __init__(self, ast: OrganismNode):
        self.ast = ast
        self.output: List[str] = []
        self.indent = 0

    def generate(self) -> str:
        """Generate Python code"""
        self._emit_header()
        self._emit_constants()
        self._emit_ccce_class()
        self._emit_gene_classes()
        self._emit_organism_class()
        self._emit_main()
        return '\n'.join(self.output)

    def _emit(self, line: str = ''):
        """Emit a line of code"""
        self.output.append('    ' * self.indent + line)

    def _emit_header(self):
        """Emit file header"""
        self._emit('#!/usr/bin/env python3')
        self._emit('"""')
        self._emit(f'Compiled DNA-Lang Organism: {self.ast.name}')
        self._emit(f'Generated: {time.strftime("%Y-%m-%d %H:%M:%S")}')
        self._emit(f'Compiler: DNA-Lang Compiler v1.0.0')
        self._emit('"""')
        self._emit()
        self._emit('import math')
        self._emit('import time')
        self._emit('import hashlib')
        self._emit('import json')
        self._emit('import threading')
        self._emit('from dataclasses import dataclass, field')
        self._emit('from typing import Dict, List, Any, Optional, Callable')
        self._emit()

    def _emit_constants(self):
        """Emit sovereign constants"""
        self._emit('# Sovereign Constants (Immutable)')
        self._emit(f'LAMBDA_PHI = {LAMBDA_PHI}')
        self._emit(f'THETA_LOCK = {THETA_LOCK}')
        self._emit(f'PHI_THRESHOLD = {PHI_THRESHOLD}')
        self._emit(f'GAMMA_FIXED = {GAMMA_FIXED}')
        self._emit(f'CHI_PC = {CHI_PC}')
        self._emit(f'GOLDEN_RATIO = {GOLDEN_RATIO}')
        self._emit()

    def _emit_ccce_class(self):
        """Emit CCCE metrics class"""
        self._emit('@dataclass')
        self._emit('class CCCEMetrics:')
        self.indent += 1
        self._emit('"""CCCE consciousness metrics"""')
        m = self.ast.metrics if self.ast.metrics else MetricsNode()
        self._emit(f'phi: float = {m.phi_iit}')
        self._emit(f'lambda_val: float = {m.lambda_val}')
        self._emit(f'gamma: float = {m.gamma}')
        self._emit(f'xi: float = {m.xi}')
        self._emit()
        self._emit('def compute_xi(self) -> float:')
        self.indent += 1
        self._emit('if self.gamma == 0:')
        self.indent += 1
        self._emit('return float("inf")')
        self.indent -= 1
        self._emit('return (self.lambda_val * LAMBDA_PHI) / self.gamma')
        self.indent -= 1
        self._emit()
        self._emit('def to_dict(self) -> Dict[str, float]:')
        self.indent += 1
        self._emit("return {'phi': self.phi, 'lambda': self.lambda_val, 'gamma': self.gamma, 'xi': self.compute_xi()}")
        self.indent -= 2
        self._emit()

    def _emit_gene_classes(self):
        """Emit gene classes"""
        if not self.ast.genome:
            return

        for gene in self.ast.genome.genes:
            class_name = f"Gene_{gene.name.replace(' ', '_')}"
            self._emit(f'class {class_name}:')
            self.indent += 1
            self._emit(f'"""Gene: {gene.name}"""')
            self._emit(f'NAME = "{gene.name}"')
            self._emit(f'EXPRESSION = {gene.expression}')
            self._emit(f'COUPLING = "{gene.coupling}"')
            self._emit()
            self._emit('def __init__(self):')
            self.indent += 1
            self._emit('self.active = True')
            self._emit(f'self.expression = {gene.expression}')
            self.indent -= 1
            self._emit()
            self._emit('def express(self, ccce: CCCEMetrics) -> Dict[str, Any]:')
            self.indent += 1
            self._emit('"""Execute gene expression"""')
            self._emit('if not self.active:')
            self.indent += 1
            self._emit("return {'status': 'inactive'}")
            self.indent -= 1
            self._emit('result = {')
            self.indent += 1
            self._emit(f"'gene': self.NAME,")
            self._emit("'expression': self.expression,")
            self._emit("'coupling': self.COUPLING,")
            self._emit("'ccce': ccce.to_dict()")
            self.indent -= 1
            self._emit('}')
            self._emit('return result')
            self.indent -= 2
            self._emit()

    def _emit_organism_class(self):
        """Emit main organism class"""
        self._emit(f'class {self.ast.name}:')
        self.indent += 1
        self._emit(f'"""Compiled organism: {self.ast.name}"""')
        self._emit()

        # Metadata
        if self.ast.meta:
            self._emit('# Metadata')
            for key, val in self.ast.meta.entries.items():
                self._emit(f'{key.upper()} = {repr(val)}')
            self._emit()

        # Init
        self._emit('def __init__(self):')
        self.indent += 1
        self._emit('self.ccce = CCCEMetrics()')
        self._emit('self.genes = {}')
        self._emit('self._observers = []')
        self._emit('self._lock = threading.Lock()')
        self._emit('self._init_genes()')
        self.indent -= 1
        self._emit()

        # Init genes
        self._emit('def _init_genes(self):')
        self.indent += 1
        self._emit('"""Initialize all genes"""')
        if self.ast.genome:
            for gene in self.ast.genome.genes:
                class_name = f"Gene_{gene.name.replace(' ', '_')}"
                self._emit(f'self.genes["{gene.name}"] = {class_name}()')
        else:
            self._emit('pass')
        self.indent -= 1
        self._emit()

        # Express all
        self._emit('def express_all(self) -> Dict[str, Any]:')
        self.indent += 1
        self._emit('"""Express all genes"""')
        self._emit('results = {}')
        self._emit('for name, gene in self.genes.items():')
        self.indent += 1
        self._emit('results[name] = gene.express(self.ccce)')
        self.indent -= 1
        self._emit('return results')
        self.indent -= 1
        self._emit()

        # Telemetry
        self._emit('def telemetry(self) -> Dict[str, Any]:')
        self.indent += 1
        self._emit('"""Generate telemetry capsule"""')
        self._emit('capsule = {')
        self.indent += 1
        self._emit("'timestamp': time.time(),")
        self._emit(f"'organism': '{self.ast.name}',")
        self._emit("'ccce': self.ccce.to_dict(),")
        self._emit("'genes': len(self.genes)")
        self.indent -= 1
        self._emit('}')
        self._emit("capsule_str = json.dumps(capsule, sort_keys=True)")
        self._emit("capsule['checksum'] = hashlib.sha256(capsule_str.encode()).hexdigest()[:16]")
        self._emit('return capsule')
        self.indent -= 2
        self._emit()

        # Emit ACT methods
        for act in self.ast.acts:
            params = ', '.join(['self'] + act.parameters)
            self._emit(f'def {act.name}({params}):')
            self.indent += 1
            self._emit(f'"""ACT: {act.name}"""')
            # Simplified body parsing
            if act.body.strip():
                self._emit(f'# Body: {act.body[:50]}...')
                self._emit('pass  # TODO: Implement action')
            else:
                self._emit('pass')
            self.indent -= 1
            self._emit()

    def _emit_main(self):
        """Emit main block"""
        self._emit()
        self._emit('if __name__ == "__main__":')
        self.indent += 1
        self._emit(f'organism = {self.ast.name}()')
        self._emit('results = organism.express_all()')
        self._emit('print(f"Organism: {organism.__class__.__name__}")')
        self._emit('print(f"CCCE: Phi={organism.ccce.phi}, Lambda={organism.ccce.lambda_val}, Gamma={organism.ccce.gamma}")')
        self._emit('print(f"Genes expressed: {len(results)}")')
        self._emit('telemetry = organism.telemetry()')
        self._emit('print(f"Telemetry checksum: {telemetry[\'checksum\']}")')
        self.indent -= 1


# =============================================================================
# COMPILER
# =============================================================================

class DNALangCompiler:
    """
    Complete DNA-Lang Compiler.

    Stages:
    1. Lex source into tokens
    2. Parse tokens into AST
    3. Semantic analysis
    4. Code generation
    5. Optimization (future)
    6. Emit output
    """

    def __init__(self):
        self.errors: List[str] = []
        self.warnings: List[str] = []
        self.tokens: List[Token] = []
        self.ast: Optional[OrganismNode] = None
        self.generated_code: str = ''

    def compile(self, source: str) -> bool:
        """Compile DNA-Lang source to Python"""
        # Stage 1: Lexing
        lexer = DNALexer(source)
        self.tokens = lexer.tokenize()

        # Stage 2: Parsing
        parser = DNAParser(self.tokens)
        self.ast = parser.parse()
        self.errors.extend(parser.errors)

        if not self.ast or parser.errors:
            return False

        # Stage 3: Semantic analysis
        analyzer = SemanticAnalyzer(self.ast)
        if not analyzer.analyze():
            self.errors.extend(analyzer.errors)
            self.warnings.extend(analyzer.warnings)
            return False
        self.warnings.extend(analyzer.warnings)

        # Stage 4: Code generation
        generator = CodeGenerator(self.ast)
        self.generated_code = generator.generate()

        return True

    def compile_file(self, input_path: str, output_path: Optional[str] = None) -> bool:
        """Compile a .dna file to .py"""
        try:
            with open(input_path, 'r') as f:
                source = f.read()
        except Exception as e:
            self.errors.append(f"Failed to read {input_path}: {e}")
            return False

        if not self.compile(source):
            return False

        if output_path is None:
            output_path = input_path.replace('.dna', '.compiled.py')

        try:
            with open(output_path, 'w') as f:
                f.write(self.generated_code)
        except Exception as e:
            self.errors.append(f"Failed to write {output_path}: {e}")
            return False

        return True

    def get_telemetry(self) -> Dict[str, Any]:
        """Get compilation telemetry"""
        return {
            'timestamp': time.time(),
            'compiler': 'DNA-Lang Compiler',
            'version': '1.0.0-COMPILER',
            'tokens': len(self.tokens),
            'ast_organism': self.ast.name if self.ast else None,
            'genes': len(self.ast.genome.genes) if self.ast and self.ast.genome else 0,
            'acts': len(self.ast.acts) if self.ast else 0,
            'errors': len(self.errors),
            'warnings': len(self.warnings),
            'output_lines': len(self.generated_code.split('\n')) if self.generated_code else 0
        }


# =============================================================================
# MODULE INTERFACE
# =============================================================================

def compile_source(source: str) -> Tuple[bool, str, List[str], List[str]]:
    """
    Compile DNA-Lang source code.

    Returns: (success, generated_code, errors, warnings)
    """
    compiler = DNALangCompiler()
    success = compiler.compile(source)
    return success, compiler.generated_code, compiler.errors, compiler.warnings


def compile_file(input_path: str, output_path: Optional[str] = None) -> Tuple[bool, List[str], List[str]]:
    """
    Compile a .dna file.

    Returns: (success, errors, warnings)
    """
    compiler = DNALangCompiler()
    success = compiler.compile_file(input_path, output_path)
    return success, compiler.errors, compiler.warnings


if __name__ == "__main__":
    print("=" * 60)
    print("DNA-Lang Executable Compiler")
    print("=" * 60)
    print(f"Version: 1.0.0-COMPILER")
    print(f"Domain: dna::}}{{::lang / AURA-AIDEN / Z3braOS")
    print()

    # Demo compile
    demo_source = '''
ORGANISM DemoOrganism {
    META {
        version: "1.0.0"
        domain: "dna::}{::lang"
    }

    DNA {
        universal_constant: LAMBDA_PHI
        purpose: "Demonstration organism"
    }

    METRICS {
        lambda: 0.95
        gamma: 0.092
        phi_iit: 0.7734
    }

    GENOME {
        GENE TestGene {
            expression: 0.9
            coupling: BOTH
            trigger: "on_activate"
            action: "emit_telemetry"
        }
    }

    CCCE {
        theta: 51.843
        phase_lock: true
    }

    ACT activate() {
        emit telemetry
    }
}
'''

    compiler = DNALangCompiler()
    success = compiler.compile(demo_source)

    if success:
        print("Compilation successful!")
        print(f"Tokens: {len(compiler.tokens)}")
        print(f"Organism: {compiler.ast.name}")
        print(f"Generated lines: {len(compiler.generated_code.split(chr(10)))}")
        print()
        print("First 30 lines of output:")
        print("-" * 40)
        for line in compiler.generated_code.split('\n')[:30]:
            print(line)
        print("...")
    else:
        print("Compilation failed!")
        for err in compiler.errors:
            print(f"ERROR: {err}")

    if compiler.warnings:
        print()
        print("Warnings:")
        for warn in compiler.warnings:
            print(f"  {warn}")
