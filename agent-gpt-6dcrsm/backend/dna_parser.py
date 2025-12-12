"""
dna::}{::lang Parser for 6dCRSM AgentGPT

Parses .dna organism files and converts them to executable Python structures.
Sovereign implementation - zero external dependencies for core parsing.
"""

import re
from dataclasses import dataclass, field
from typing import Dict, List, Any, Optional, Tuple
from enum import Enum
import json


# ═══════════════════════════════════════════════════════════════════════════════
# DNA-LANG TOKEN TYPES
# ═══════════════════════════════════════════════════════════════════════════════

class TokenType(Enum):
    """dna::}{::lang token types"""
    ORGANISM = "ORGANISM"
    META = "META"
    DNA = "DNA"
    METRICS = "METRICS"
    GENOME = "GENOME"
    GENE = "GENE"
    AGENTS = "AGENTS"
    OPERATORS = "OPERATORS"
    CCCE = "CCCE"
    ACT = "ACT"

    # Literals
    IDENTIFIER = "IDENTIFIER"
    STRING = "STRING"
    NUMBER = "NUMBER"
    BOOLEAN = "BOOLEAN"

    # Symbols
    LBRACE = "{"
    RBRACE = "}"
    LPAREN = "("
    RPAREN = ")"
    LBRACKET = "["
    RBRACKET = "]"
    EQUALS = "="
    SEMICOLON = ";"
    COLON = ":"
    COMMA = ","
    DOT = "."
    ARROW = "=>"

    # Keywords
    FIELD = "field"
    OPERATOR = "operator"
    INPUT = "input"
    OUTPUT = "output"
    ACTION = "action"
    TRIGGER = "trigger"
    EXPRESSION = "expression"
    RETURN = "return"
    IF = "if"
    WHILE = "while"
    MATCH = "match"

    # Special
    COMMENT = "COMMENT"
    NEWLINE = "NEWLINE"
    EOF = "EOF"


@dataclass
class Token:
    """dna::}{::lang token"""
    type: TokenType
    value: Any
    line: int
    column: int


# ═══════════════════════════════════════════════════════════════════════════════
# DNA-LANG LEXER
# ═══════════════════════════════════════════════════════════════════════════════

class DNALexer:
    """Lexer for dna::}{::lang"""

    KEYWORDS = {
        "ORGANISM", "META", "DNA", "METRICS", "GENOME", "GENE",
        "AGENTS", "OPERATORS", "CCCE", "ACT",
        "field", "operator", "input", "output", "action",
        "trigger", "expression", "return", "if", "else",
        "while", "for", "match", "true", "false", "null",
        "law", "constraint", "emit_telemetry"
    }

    def __init__(self, source: str):
        self.source = source
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens: List[Token] = []

    def tokenize(self) -> List[Token]:
        """Tokenize the source code"""
        while self.pos < len(self.source):
            self._skip_whitespace()
            if self.pos >= len(self.source):
                break

            char = self.source[self.pos]

            # Comments
            if char == '/' and self._peek() == '/':
                self._skip_line_comment()
                continue

            # Strings
            if char == '"':
                self._read_string()
                continue

            # Numbers
            if char.isdigit() or (char == '-' and self._peek().isdigit()):
                self._read_number()
                continue

            # Identifiers and keywords
            if char.isalpha() or char == '_':
                self._read_identifier()
                continue

            # Symbols
            if char == '{':
                self._add_token(TokenType.LBRACE, char)
            elif char == '}':
                self._add_token(TokenType.RBRACE, char)
            elif char == '(':
                self._add_token(TokenType.LPAREN, char)
            elif char == ')':
                self._add_token(TokenType.RPAREN, char)
            elif char == '[':
                self._add_token(TokenType.LBRACKET, char)
            elif char == ']':
                self._add_token(TokenType.RBRACKET, char)
            elif char == '=':
                if self._peek() == '>':
                    self._advance()
                    self._add_token(TokenType.ARROW, "=>")
                else:
                    self._add_token(TokenType.EQUALS, char)
            elif char == ';':
                self._add_token(TokenType.SEMICOLON, char)
            elif char == ':':
                self._add_token(TokenType.COLON, char)
            elif char == ',':
                self._add_token(TokenType.COMMA, char)
            elif char == '.':
                self._add_token(TokenType.DOT, char)
            else:
                # Skip unknown characters
                pass

            self._advance()

        self._add_token(TokenType.EOF, "")
        return self.tokens

    def _advance(self):
        """Advance to next character"""
        if self.pos < len(self.source):
            if self.source[self.pos] == '\n':
                self.line += 1
                self.column = 1
            else:
                self.column += 1
            self.pos += 1

    def _peek(self) -> str:
        """Peek at next character"""
        if self.pos + 1 < len(self.source):
            return self.source[self.pos + 1]
        return ''

    def _skip_whitespace(self):
        """Skip whitespace characters"""
        while self.pos < len(self.source) and self.source[self.pos] in ' \t\n\r':
            self._advance()

    def _skip_line_comment(self):
        """Skip line comment"""
        while self.pos < len(self.source) and self.source[self.pos] != '\n':
            self._advance()

    def _read_string(self) -> None:
        """Read a string literal"""
        start_line = self.line
        start_col = self.column
        self._advance()  # Skip opening quote

        value = ""
        while self.pos < len(self.source) and self.source[self.pos] != '"':
            if self.source[self.pos] == '\\':
                self._advance()
                if self.pos < len(self.source):
                    escape_char = self.source[self.pos]
                    if escape_char == 'n':
                        value += '\n'
                    elif escape_char == 't':
                        value += '\t'
                    elif escape_char == '"':
                        value += '"'
                    else:
                        value += escape_char
            else:
                value += self.source[self.pos]
            self._advance()

        self.tokens.append(Token(TokenType.STRING, value, start_line, start_col))

    def _read_number(self) -> None:
        """Read a number literal"""
        start_line = self.line
        start_col = self.column
        value = ""

        # Handle negative
        if self.source[self.pos] == '-':
            value += '-'
            self._advance()

        # Integer part
        while self.pos < len(self.source) and self.source[self.pos].isdigit():
            value += self.source[self.pos]
            self._advance()

        # Decimal part
        if self.pos < len(self.source) and self.source[self.pos] == '.':
            value += '.'
            self._advance()
            while self.pos < len(self.source) and self.source[self.pos].isdigit():
                value += self.source[self.pos]
                self._advance()

        # Scientific notation
        if self.pos < len(self.source) and self.source[self.pos] in 'eE':
            value += self.source[self.pos]
            self._advance()
            if self.pos < len(self.source) and self.source[self.pos] in '+-':
                value += self.source[self.pos]
                self._advance()
            while self.pos < len(self.source) and self.source[self.pos].isdigit():
                value += self.source[self.pos]
                self._advance()

        # Convert to number
        if '.' in value or 'e' in value.lower():
            num_value = float(value)
        else:
            num_value = int(value)

        self.tokens.append(Token(TokenType.NUMBER, num_value, start_line, start_col))
        self.pos -= 1  # Back up one since we'll advance in main loop

    def _read_identifier(self) -> None:
        """Read an identifier or keyword"""
        start_line = self.line
        start_col = self.column
        value = ""

        while self.pos < len(self.source) and (
            self.source[self.pos].isalnum() or self.source[self.pos] == '_'
        ):
            value += self.source[self.pos]
            self._advance()

        # Check for keywords
        if value in self.KEYWORDS:
            if value == "true":
                self.tokens.append(Token(TokenType.BOOLEAN, True, start_line, start_col))
            elif value == "false":
                self.tokens.append(Token(TokenType.BOOLEAN, False, start_line, start_col))
            else:
                token_type = getattr(TokenType, value.upper(), TokenType.IDENTIFIER)
                self.tokens.append(Token(token_type, value, start_line, start_col))
        else:
            self.tokens.append(Token(TokenType.IDENTIFIER, value, start_line, start_col))

        self.pos -= 1  # Back up one

    def _add_token(self, token_type: TokenType, value: Any):
        """Add a token to the list"""
        self.tokens.append(Token(token_type, value, self.line, self.column))


# ═══════════════════════════════════════════════════════════════════════════════
# DNA-LANG AST NODES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class ASTNode:
    """Base AST node"""
    node_type: str


@dataclass
class OrganismNode(ASTNode):
    """ORGANISM definition"""
    name: str
    meta: Dict[str, Any] = field(default_factory=dict)
    dna: Dict[str, Any] = field(default_factory=dict)
    metrics: Dict[str, Any] = field(default_factory=dict)
    genome: Dict[str, Any] = field(default_factory=dict)
    agents: Dict[str, Any] = field(default_factory=dict)
    operators: Dict[str, Any] = field(default_factory=dict)
    ccce: Dict[str, Any] = field(default_factory=dict)
    acts: Dict[str, Any] = field(default_factory=dict)


@dataclass
class GeneNode(ASTNode):
    """GENE definition"""
    name: str
    expression: float = 1.0
    trigger: str = "manual"
    action: str = ""


@dataclass
class AgentNode(ASTNode):
    """AGENT (AURA/AIDEN) definition"""
    name: str
    role: str = ""
    pole: str = ""
    operation: str = ""
    functions: List[str] = field(default_factory=list)
    genes: List[GeneNode] = field(default_factory=list)


@dataclass
class OperatorNode(ASTNode):
    """OPERATOR definition"""
    name: str
    inputs: List[Tuple[str, str]] = field(default_factory=list)
    outputs: List[Tuple[str, str]] = field(default_factory=list)
    trigger: Optional[str] = None
    action: str = ""


@dataclass
class ActNode(ASTNode):
    """ACT function definition"""
    name: str
    params: List[Tuple[str, str]] = field(default_factory=list)
    body: str = ""


# ═══════════════════════════════════════════════════════════════════════════════
# DNA-LANG PARSER
# ═══════════════════════════════════════════════════════════════════════════════

class DNAParser:
    """Parser for dna::}{::lang"""

    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0

    def parse(self) -> OrganismNode:
        """Parse tokens into AST"""
        return self._parse_organism()

    def _current(self) -> Token:
        """Get current token"""
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return Token(TokenType.EOF, "", 0, 0)

    def _advance(self) -> Token:
        """Advance and return current token"""
        token = self._current()
        self.pos += 1
        return token

    def _expect(self, token_type: TokenType) -> Token:
        """Expect a specific token type"""
        token = self._current()
        if token.type != token_type:
            raise SyntaxError(
                f"Expected {token_type}, got {token.type} at line {token.line}"
            )
        return self._advance()

    def _parse_organism(self) -> OrganismNode:
        """Parse ORGANISM block"""
        self._expect(TokenType.ORGANISM)
        name = self._expect(TokenType.IDENTIFIER).value
        self._expect(TokenType.LBRACE)

        organism = OrganismNode(node_type="ORGANISM", name=name)

        while self._current().type != TokenType.RBRACE:
            if self._current().type == TokenType.EOF:
                break

            section = self._current().type

            if section == TokenType.META:
                organism.meta = self._parse_block()
            elif section == TokenType.DNA:
                organism.dna = self._parse_block()
            elif section == TokenType.METRICS:
                organism.metrics = self._parse_block()
            elif section == TokenType.GENOME:
                organism.genome = self._parse_genome()
            elif section == TokenType.AGENTS:
                organism.agents = self._parse_agents()
            elif section == TokenType.OPERATORS:
                organism.operators = self._parse_operators()
            elif section == TokenType.CCCE:
                organism.ccce = self._parse_block()
            elif section == TokenType.ACT:
                act = self._parse_act()
                organism.acts[act.name] = act
            else:
                self._advance()

        self._expect(TokenType.RBRACE)
        return organism

    def _parse_block(self) -> Dict[str, Any]:
        """Parse a simple key=value block"""
        self._advance()  # Skip block name
        self._expect(TokenType.LBRACE)

        result = {}

        while self._current().type != TokenType.RBRACE:
            if self._current().type == TokenType.EOF:
                break

            if self._current().type == TokenType.IDENTIFIER:
                key = self._advance().value
                self._expect(TokenType.EQUALS)
                value = self._parse_value()
                result[key] = value

                if self._current().type == TokenType.SEMICOLON:
                    self._advance()
            else:
                self._advance()

        self._expect(TokenType.RBRACE)
        return result

    def _parse_value(self) -> Any:
        """Parse a value"""
        token = self._current()

        if token.type == TokenType.STRING:
            return self._advance().value
        elif token.type == TokenType.NUMBER:
            return self._advance().value
        elif token.type == TokenType.BOOLEAN:
            return self._advance().value
        elif token.type == TokenType.LBRACKET:
            return self._parse_array()
        elif token.type == TokenType.LBRACE:
            return self._parse_object()
        elif token.type == TokenType.IDENTIFIER:
            return self._advance().value
        else:
            self._advance()
            return None

    def _parse_array(self) -> List[Any]:
        """Parse an array"""
        self._expect(TokenType.LBRACKET)
        result = []

        while self._current().type != TokenType.RBRACKET:
            if self._current().type == TokenType.EOF:
                break

            value = self._parse_value()
            if value is not None:
                result.append(value)

            if self._current().type == TokenType.COMMA:
                self._advance()

        self._expect(TokenType.RBRACKET)
        return result

    def _parse_object(self) -> Dict[str, Any]:
        """Parse an object"""
        self._expect(TokenType.LBRACE)
        result = {}

        while self._current().type != TokenType.RBRACE:
            if self._current().type == TokenType.EOF:
                break

            if self._current().type == TokenType.IDENTIFIER:
                key = self._advance().value
                if self._current().type == TokenType.COLON:
                    self._advance()
                elif self._current().type == TokenType.EQUALS:
                    self._advance()
                value = self._parse_value()
                result[key] = value

                if self._current().type in (TokenType.COMMA, TokenType.SEMICOLON):
                    self._advance()
            else:
                self._advance()

        self._expect(TokenType.RBRACE)
        return result

    def _parse_genome(self) -> Dict[str, Any]:
        """Parse GENOME block with fields and genes"""
        self._advance()  # Skip GENOME
        self._expect(TokenType.LBRACE)

        result = {"fields": {}, "genes": {}}

        while self._current().type != TokenType.RBRACE:
            if self._current().type == TokenType.EOF:
                break

            if self._current().value == "field":
                self._advance()
                field_name = self._expect(TokenType.IDENTIFIER).value
                self._expect(TokenType.COLON)
                field_type = self._expect(TokenType.IDENTIFIER).value
                self._expect(TokenType.EQUALS)
                field_value = self._parse_value()
                result["fields"][field_name] = {
                    "type": field_type,
                    "value": field_value
                }
                if self._current().type == TokenType.SEMICOLON:
                    self._advance()

            elif self._current().type == TokenType.GENE:
                gene = self._parse_gene()
                result["genes"][gene.name] = gene

            else:
                self._advance()

        self._expect(TokenType.RBRACE)
        return result

    def _parse_gene(self) -> GeneNode:
        """Parse GENE definition"""
        self._expect(TokenType.GENE)
        name = self._expect(TokenType.IDENTIFIER).value
        self._expect(TokenType.LBRACE)

        gene = GeneNode(node_type="GENE", name=name)

        while self._current().type != TokenType.RBRACE:
            if self._current().type == TokenType.EOF:
                break

            if self._current().value == "expression":
                self._advance()
                self._expect(TokenType.EQUALS)
                gene.expression = self._parse_value()
                if self._current().type == TokenType.SEMICOLON:
                    self._advance()

            elif self._current().value == "trigger":
                self._advance()
                self._expect(TokenType.EQUALS)
                gene.trigger = self._parse_value()
                if self._current().type == TokenType.SEMICOLON:
                    self._advance()

            elif self._current().value == "action":
                self._advance()
                gene.action = self._parse_action_block()

            else:
                self._advance()

        self._expect(TokenType.RBRACE)
        return gene

    def _parse_agents(self) -> Dict[str, AgentNode]:
        """Parse AGENTS block"""
        self._advance()  # Skip AGENTS
        self._expect(TokenType.LBRACE)

        result = {}

        while self._current().type != TokenType.RBRACE:
            if self._current().type == TokenType.EOF:
                break

            if self._current().type == TokenType.IDENTIFIER:
                agent_name = self._advance().value
                self._expect(TokenType.LBRACE)

                agent = AgentNode(node_type="AGENT", name=agent_name)

                while self._current().type != TokenType.RBRACE:
                    if self._current().type == TokenType.EOF:
                        break

                    if self._current().type == TokenType.IDENTIFIER:
                        key = self._advance().value
                        if key == "role":
                            self._expect(TokenType.EQUALS)
                            agent.role = self._parse_value()
                        elif key == "pole":
                            self._expect(TokenType.EQUALS)
                            agent.pole = self._parse_value()
                        elif key == "operation":
                            self._expect(TokenType.EQUALS)
                            agent.operation = self._parse_value()
                        elif key == "functions":
                            self._expect(TokenType.EQUALS)
                            agent.functions = self._parse_value()
                        if self._current().type == TokenType.SEMICOLON:
                            self._advance()

                    elif self._current().value == "gene":
                        gene = self._parse_gene()
                        agent.genes.append(gene)

                    else:
                        self._advance()

                self._expect(TokenType.RBRACE)
                result[agent_name] = agent
            else:
                self._advance()

        self._expect(TokenType.RBRACE)
        return result

    def _parse_operators(self) -> Dict[str, OperatorNode]:
        """Parse OPERATORS block"""
        self._advance()  # Skip OPERATORS
        self._expect(TokenType.LBRACE)

        result = {}

        while self._current().type != TokenType.RBRACE:
            if self._current().type == TokenType.EOF:
                break

            if self._current().value == "operator":
                op = self._parse_operator()
                result[op.name] = op
            else:
                self._advance()

        self._expect(TokenType.RBRACE)
        return result

    def _parse_operator(self) -> OperatorNode:
        """Parse OPERATOR definition"""
        self._advance()  # Skip 'operator'
        name = self._expect(TokenType.IDENTIFIER).value
        self._expect(TokenType.LBRACE)

        operator = OperatorNode(node_type="OPERATOR", name=name)

        while self._current().type != TokenType.RBRACE:
            if self._current().type == TokenType.EOF:
                break

            if self._current().value == "input":
                self._advance()
                self._expect(TokenType.LPAREN)
                # Parse input params
                while self._current().type != TokenType.RPAREN:
                    if self._current().type == TokenType.IDENTIFIER:
                        param_name = self._advance().value
                        self._expect(TokenType.COLON)
                        param_type = self._advance().value
                        operator.inputs.append((param_name, param_type))
                        if self._current().type == TokenType.COMMA:
                            self._advance()
                    else:
                        self._advance()
                self._expect(TokenType.RPAREN)

            elif self._current().value == "output":
                self._advance()
                self._expect(TokenType.LPAREN)
                # Parse output params
                while self._current().type != TokenType.RPAREN:
                    if self._current().type == TokenType.IDENTIFIER:
                        param_name = self._advance().value
                        self._expect(TokenType.COLON)
                        param_type = self._advance().value
                        operator.outputs.append((param_name, param_type))
                        if self._current().type == TokenType.COMMA:
                            self._advance()
                    else:
                        self._advance()
                self._expect(TokenType.RPAREN)

            elif self._current().value == "trigger":
                self._advance()
                self._expect(TokenType.COLON)
                operator.trigger = self._parse_expression_line()

            elif self._current().value == "action":
                self._advance()
                operator.action = self._parse_action_block()

            else:
                self._advance()

        self._expect(TokenType.RBRACE)
        return operator

    def _parse_act(self) -> ActNode:
        """Parse ACT function definition"""
        self._expect(TokenType.ACT)
        name = self._expect(TokenType.IDENTIFIER).value
        self._expect(TokenType.LPAREN)

        params = []
        while self._current().type != TokenType.RPAREN:
            if self._current().type == TokenType.IDENTIFIER:
                param_name = self._advance().value
                self._expect(TokenType.COLON)
                param_type = self._advance().value
                params.append((param_name, param_type))
                if self._current().type == TokenType.COMMA:
                    self._advance()
            else:
                self._advance()
        self._expect(TokenType.RPAREN)

        body = self._parse_action_block()

        return ActNode(node_type="ACT", name=name, params=params, body=body)

    def _parse_action_block(self) -> str:
        """Parse an action block, capturing the raw content"""
        self._expect(TokenType.LBRACE)

        depth = 1
        content = []

        while depth > 0 and self._current().type != TokenType.EOF:
            token = self._advance()
            if token.type == TokenType.LBRACE:
                depth += 1
                content.append("{")
            elif token.type == TokenType.RBRACE:
                depth -= 1
                if depth > 0:
                    content.append("}")
            else:
                if token.type == TokenType.STRING:
                    content.append(f'"{token.value}"')
                else:
                    content.append(str(token.value))

        return " ".join(content)

    def _parse_expression_line(self) -> str:
        """Parse a single expression line"""
        content = []
        while self._current().type not in (
            TokenType.SEMICOLON, TokenType.LBRACE,
            TokenType.RBRACE, TokenType.EOF
        ):
            token = self._advance()
            if token.type == TokenType.STRING:
                content.append(f'"{token.value}"')
            else:
                content.append(str(token.value))

        if self._current().type == TokenType.SEMICOLON:
            self._advance()

        return " ".join(content)


# ═══════════════════════════════════════════════════════════════════════════════
# PARSE FUNCTION
# ═══════════════════════════════════════════════════════════════════════════════

def parse_dna_file(filepath: str) -> OrganismNode:
    """Parse a .dna file and return the AST"""
    with open(filepath, 'r') as f:
        source = f.read()
    return parse_dna_source(source)


def parse_dna_source(source: str) -> OrganismNode:
    """Parse dna::}{::lang source code and return the AST"""
    lexer = DNALexer(source)
    tokens = lexer.tokenize()
    parser = DNAParser(tokens)
    return parser.parse()


def organism_to_dict(organism: OrganismNode) -> Dict[str, Any]:
    """Convert OrganismNode to dictionary"""
    return {
        "name": organism.name,
        "meta": organism.meta,
        "dna": organism.dna,
        "metrics": organism.metrics,
        "genome": {
            "fields": organism.genome.get("fields", {}),
            "genes": {
                name: {
                    "expression": gene.expression,
                    "trigger": gene.trigger,
                    "action": gene.action
                }
                for name, gene in organism.genome.get("genes", {}).items()
            } if organism.genome.get("genes") else {}
        },
        "agents": {
            name: {
                "role": agent.role,
                "pole": agent.pole,
                "operation": agent.operation,
                "functions": agent.functions,
                "genes": [
                    {
                        "name": g.name,
                        "expression": g.expression,
                        "trigger": g.trigger,
                        "action": g.action
                    }
                    for g in agent.genes
                ]
            }
            for name, agent in organism.agents.items()
        },
        "operators": {
            name: {
                "inputs": op.inputs,
                "outputs": op.outputs,
                "trigger": op.trigger,
                "action": op.action
            }
            for name, op in organism.operators.items()
        },
        "ccce": organism.ccce,
        "acts": {
            name: {
                "params": act.params,
                "body": act.body
            }
            for name, act in organism.acts.items()
        }
    }


# ═══════════════════════════════════════════════════════════════════════════════
# TEST
# ═══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        organism = parse_dna_file(sys.argv[1])
        print(json.dumps(organism_to_dict(organism), indent=2))
    else:
        print("Usage: python dna_parser.py <file.dna>")
