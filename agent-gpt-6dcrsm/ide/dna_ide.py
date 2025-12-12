#!/usr/bin/env python3
"""
DNA-Lang IDE - Python Vibe Coding Environment

Interactive development environment for dna::}{::lang organisms
with CCCE-aware syntax highlighting and live execution.

Author: Devin Phillip Davis
"""

import sys
import os
import asyncio
import json
from pathlib import Path
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from datetime import datetime
import hashlib

# Add parent paths
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))
sys.path.insert(0, str(Path(__file__).parent.parent / "runtime"))

from config import LAMBDA_PHI, THETA_LOCK, PHI_THRESHOLD, GAMMA_FIXED
from dna_parser import parse_dna_source, organism_to_dict, DNALexer, TokenType
from dna_vm import DNAVM, create_vm, TelemetryCapsule


# ═══════════════════════════════════════════════════════════════════════════════
# SYNTAX HIGHLIGHTING
# ═══════════════════════════════════════════════════════════════════════════════

# ANSI color codes
class Colors:
    RESET = '\033[0m'
    BOLD = '\033[1m'
    DIM = '\033[2m'

    # Token colors
    KEYWORD = '\033[38;5;198m'      # Magenta (AIDEN)
    IDENTIFIER = '\033[38;5;51m'    # Cyan (AURA)
    STRING = '\033[38;5;220m'       # Gold (Phi)
    NUMBER = '\033[38;5;40m'        # Green (Lambda)
    COMMENT = '\033[38;5;245m'      # Gray
    OPERATOR = '\033[38;5;141m'     # Purple (Xi)
    BRACE = '\033[38;5;208m'        # Orange
    ERROR = '\033[38;5;196m'        # Red (Gamma)

    # Status colors
    SUCCESS = '\033[38;5;40m'
    WARNING = '\033[38;5;220m'
    INFO = '\033[38;5;51m'


KEYWORD_COLORS = {
    'ORGANISM': Colors.KEYWORD + Colors.BOLD,
    'META': Colors.KEYWORD,
    'DNA': Colors.KEYWORD,
    'METRICS': Colors.KEYWORD,
    'GENOME': Colors.KEYWORD,
    'GENE': Colors.KEYWORD,
    'AGENTS': Colors.KEYWORD,
    'OPERATORS': Colors.KEYWORD,
    'CCCE': Colors.KEYWORD,
    'ACT': Colors.KEYWORD,
    'field': Colors.OPERATOR,
    'operator': Colors.OPERATOR,
    'action': Colors.OPERATOR,
    'trigger': Colors.OPERATOR,
    'expression': Colors.OPERATOR,
    'return': Colors.OPERATOR,
    'if': Colors.OPERATOR,
    'while': Colors.OPERATOR,
    'match': Colors.OPERATOR,
}


def syntax_highlight(source: str) -> str:
    """Apply syntax highlighting to DNA-Lang source"""
    try:
        lexer = DNALexer(source)
        tokens = lexer.tokenize()

        result = []
        last_pos = 0

        for token in tokens:
            if token.type == TokenType.EOF:
                break

            # Add any skipped characters (whitespace, etc.)
            # This is a simplified approach

            # Color based on token type
            color = Colors.RESET

            if token.type == TokenType.STRING:
                color = Colors.STRING
            elif token.type == TokenType.NUMBER:
                color = Colors.NUMBER
            elif token.type in (TokenType.LBRACE, TokenType.RBRACE):
                color = Colors.BRACE
            elif token.type == TokenType.IDENTIFIER:
                if token.value in KEYWORD_COLORS:
                    color = KEYWORD_COLORS[token.value]
                else:
                    color = Colors.IDENTIFIER
            elif token.type in (TokenType.ORGANISM, TokenType.META, TokenType.DNA,
                                TokenType.METRICS, TokenType.GENOME, TokenType.GENE,
                                TokenType.AGENTS, TokenType.OPERATORS, TokenType.CCCE,
                                TokenType.ACT):
                color = Colors.KEYWORD + Colors.BOLD
            elif token.type in (TokenType.EQUALS, TokenType.COLON, TokenType.ARROW):
                color = Colors.OPERATOR

            # Format token
            if token.type == TokenType.STRING:
                result.append(f'{color}"{token.value}"{Colors.RESET}')
            else:
                result.append(f'{color}{token.value}{Colors.RESET}')

        return ' '.join(result)

    except Exception:
        return source


# ═══════════════════════════════════════════════════════════════════════════════
# IDE STATE
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class IDEState:
    """IDE state"""
    current_file: Optional[Path] = None
    source: str = ""
    modified: bool = False

    # VM
    vm: Optional[DNAVM] = None
    organism_loaded: bool = False

    # History
    command_history: List[str] = field(default_factory=list)
    output_history: List[str] = field(default_factory=list)

    # CCCE
    lambda_val: float = 0.95
    gamma_val: float = GAMMA_FIXED
    phi_val: float = PHI_THRESHOLD


# ═══════════════════════════════════════════════════════════════════════════════
# IDE CLASS
# ═══════════════════════════════════════════════════════════════════════════════

class DNALangIDE:
    """Interactive DNA-Lang Development Environment"""

    BANNER = f"""
{Colors.KEYWORD}╔═══════════════════════════════════════════════════════════════════════════════╗
║{Colors.RESET}                     {Colors.BOLD}dna::}}{{::lang IDE v1.0.0{Colors.RESET}                               {Colors.KEYWORD}║
║{Colors.RESET}                  {Colors.DIM}Python Vibe Coding Environment{Colors.RESET}                          {Colors.KEYWORD}║
╠═══════════════════════════════════════════════════════════════════════════════╣{Colors.RESET}
{Colors.KEYWORD}║{Colors.RESET}  {Colors.NUMBER}ΛΦ = 2.176435e-8{Colors.RESET}   {Colors.STRING}θ_lock = 51.843°{Colors.RESET}   {Colors.IDENTIFIER}Φ_thresh = 0.7734{Colors.RESET}        {Colors.KEYWORD}║
╠═══════════════════════════════════════════════════════════════════════════════╣{Colors.RESET}
{Colors.KEYWORD}║{Colors.RESET}  Commands: {Colors.IDENTIFIER}:load{Colors.RESET} {Colors.IDENTIFIER}:save{Colors.RESET} {Colors.IDENTIFIER}:run{Colors.RESET} {Colors.IDENTIFIER}:parse{Colors.RESET} {Colors.IDENTIFIER}:ccce{Colors.RESET} {Colors.IDENTIFIER}:help{Colors.RESET} {Colors.IDENTIFIER}:quit{Colors.RESET}         {Colors.KEYWORD}║
╚═══════════════════════════════════════════════════════════════════════════════╝{Colors.RESET}
"""

    HELP_TEXT = f"""
{Colors.BOLD}DNA-Lang IDE Commands:{Colors.RESET}

  {Colors.IDENTIFIER}:load <file>{Colors.RESET}     Load a .dna organism file
  {Colors.IDENTIFIER}:save <file>{Colors.RESET}     Save current organism to file
  {Colors.IDENTIFIER}:new{Colors.RESET}             Create new organism
  {Colors.IDENTIFIER}:parse{Colors.RESET}           Parse current organism
  {Colors.IDENTIFIER}:run{Colors.RESET}             Execute organism in VM
  {Colors.IDENTIFIER}:run <goal>{Colors.RESET}      Run agent loop with goal
  {Colors.IDENTIFIER}:ccce{Colors.RESET}            Show CCCE metrics
  {Colors.IDENTIFIER}:status{Colors.RESET}          Show VM status
  {Colors.IDENTIFIER}:list{Colors.RESET}            List loaded genes
  {Colors.IDENTIFIER}:edit{Colors.RESET}            Enter edit mode
  {Colors.IDENTIFIER}:view{Colors.RESET}            View current source
  {Colors.IDENTIFIER}:clear{Colors.RESET}           Clear screen
  {Colors.IDENTIFIER}:help{Colors.RESET}            Show this help
  {Colors.IDENTIFIER}:quit{Colors.RESET}            Exit IDE

{Colors.BOLD}Physical Constants:{Colors.RESET}
  {Colors.NUMBER}ΛΦ{Colors.RESET} = {LAMBDA_PHI}    (Universal Memory Constant)
  {Colors.STRING}θ_lock{Colors.RESET} = {THETA_LOCK}°         (Torsion-locked angle)
  {Colors.IDENTIFIER}Φ_thresh{Colors.RESET} = {PHI_THRESHOLD}        (Consciousness threshold)
  {Colors.ERROR}Γ_fixed{Colors.RESET} = {GAMMA_FIXED}          (Fixed-point decoherence)
"""

    def __init__(self):
        self.state = IDEState()
        self.state.vm = create_vm()
        self.running = True

    def print_banner(self):
        """Print IDE banner"""
        print(self.BANNER)

    def print_prompt(self):
        """Print command prompt"""
        # Show file name if loaded
        file_indicator = ""
        if self.state.current_file:
            file_indicator = f" {Colors.DIM}[{self.state.current_file.name}]{Colors.RESET}"
            if self.state.modified:
                file_indicator += f"{Colors.WARNING}*{Colors.RESET}"

        # Show CCCE mini-status
        ccce = f"{Colors.NUMBER}Λ{self.state.lambda_val:.2f}{Colors.RESET}"
        ccce += f" {Colors.ERROR}Γ{self.state.gamma_val:.3f}{Colors.RESET}"

        print(f"\n{Colors.KEYWORD}dna{Colors.RESET}:{Colors.IDENTIFIER}}}{{{{{Colors.RESET}:{Colors.KEYWORD}:{Colors.RESET}lang{file_indicator} [{ccce}]")
        return input(f"{Colors.OPERATOR}>>> {Colors.RESET}")

    def clear_screen(self):
        """Clear terminal screen"""
        os.system('clear' if os.name == 'posix' else 'cls')

    async def cmd_load(self, filename: str):
        """Load a .dna file"""
        path = Path(filename)

        if not path.exists():
            print(f"{Colors.ERROR}Error: File not found: {filename}{Colors.RESET}")
            return

        try:
            self.state.source = path.read_text()
            self.state.current_file = path
            self.state.modified = False

            # Parse and load into VM
            success = await self.state.vm.load_organism(self.state.source)

            if success:
                print(f"{Colors.SUCCESS}✓ Loaded: {path.name}{Colors.RESET}")
                print(f"  Organism: {Colors.IDENTIFIER}{self.state.vm.organism.name}{Colors.RESET}")
                self.state.organism_loaded = True
            else:
                print(f"{Colors.WARNING}⚠ Loaded but failed to parse{Colors.RESET}")

        except Exception as e:
            print(f"{Colors.ERROR}Error loading file: {e}{Colors.RESET}")

    def cmd_save(self, filename: str = None):
        """Save current organism"""
        if not self.state.source:
            print(f"{Colors.ERROR}Error: No organism to save{Colors.RESET}")
            return

        path = Path(filename) if filename else self.state.current_file

        if not path:
            print(f"{Colors.ERROR}Error: No filename specified{Colors.RESET}")
            return

        try:
            path.write_text(self.state.source)
            self.state.current_file = path
            self.state.modified = False
            print(f"{Colors.SUCCESS}✓ Saved: {path.name}{Colors.RESET}")

        except Exception as e:
            print(f"{Colors.ERROR}Error saving file: {e}{Colors.RESET}")

    def cmd_new(self):
        """Create new organism template"""
        template = '''ORGANISM NewOrganism {
    META {
        version = "1.0.0";
        codename = "new_organism";
        author = "DNA-Lang IDE";
        domain = "dnalang.dev";
    }

    DNA {
        universal_constant = 2.176435e-08;
        purpose = "New organism";
        evolution_strategy = "autopoietic";
    }

    METRICS {
        lambda = 0.95;
        gamma = 0.092;
        phi_iit = 0.7734;
        xi = 2.24;
    }

    GENOME {
        field state : string = "initialized";
    }

    AGENTS {
        AURA {
            role = "Observer";
            pole = "South";
        }
        AIDEN {
            role = "Optimizer";
            pole = "North";
        }
    }

    CCCE {
        xi_coupling = 0.92;
        efficiency = 0.89;
        theta = 51.843;
        phase_lock = true;
    }

    ACT main() {
        // Main execution
        return true;
    }
}
'''
        self.state.source = template
        self.state.current_file = None
        self.state.modified = True
        print(f"{Colors.SUCCESS}✓ New organism created{Colors.RESET}")
        print(f"  Use {Colors.IDENTIFIER}:edit{Colors.RESET} to modify")

    def cmd_parse(self):
        """Parse current organism"""
        if not self.state.source:
            print(f"{Colors.ERROR}Error: No source to parse{Colors.RESET}")
            return

        try:
            organism = parse_dna_source(self.state.source)
            org_dict = organism_to_dict(organism)

            print(f"\n{Colors.BOLD}Organism: {Colors.IDENTIFIER}{organism.name}{Colors.RESET}")

            # Meta
            meta = org_dict.get('meta', {})
            print(f"\n{Colors.KEYWORD}META:{Colors.RESET}")
            for key, value in meta.items():
                print(f"  {key}: {Colors.STRING}{value}{Colors.RESET}")

            # Metrics
            metrics = org_dict.get('metrics', {})
            print(f"\n{Colors.KEYWORD}METRICS:{Colors.RESET}")
            for key, value in metrics.items():
                print(f"  {key}: {Colors.NUMBER}{value}{Colors.RESET}")

            # Agents
            agents = org_dict.get('agents', {})
            print(f"\n{Colors.KEYWORD}AGENTS:{Colors.RESET}")
            for name, agent in agents.items():
                print(f"  {Colors.IDENTIFIER}{name}{Colors.RESET}: {agent.get('role')} ({agent.get('pole')} Pole)")

            # Acts
            acts = org_dict.get('acts', {})
            print(f"\n{Colors.KEYWORD}ACTS:{Colors.RESET}")
            for name, act in acts.items():
                params = ', '.join([f"{p[0]}: {p[1]}" for p in act.get('params', [])])
                print(f"  {Colors.IDENTIFIER}{name}{Colors.RESET}({params})")

            print(f"\n{Colors.SUCCESS}✓ Parse successful{Colors.RESET}")

        except Exception as e:
            print(f"{Colors.ERROR}Parse error: {e}{Colors.RESET}")

    async def cmd_run(self, goal: str = None):
        """Run organism in VM"""
        if not self.state.organism_loaded:
            if self.state.source:
                success = await self.state.vm.load_organism(self.state.source)
                if not success:
                    print(f"{Colors.ERROR}Error: Failed to load organism{Colors.RESET}")
                    return
                self.state.organism_loaded = True
            else:
                print(f"{Colors.ERROR}Error: No organism loaded{Colors.RESET}")
                return

        try:
            print(f"\n{Colors.INFO}Starting VM...{Colors.RESET}")

            if goal:
                print(f"Goal: {Colors.STRING}{goal}{Colors.RESET}")
                result = await self.state.vm.run_agent_loop(goal, max_iterations=10)
            else:
                result = await self.state.vm.execute_act('main')

            # Update state
            self.state.lambda_val = self.state.vm.state.lambda_val
            self.state.gamma_val = self.state.vm.state.gamma_val
            self.state.phi_val = self.state.vm.state.phi_iit

            print(f"\n{Colors.SUCCESS}✓ Execution complete{Colors.RESET}")
            print(f"  τ = {self.state.vm.state.tau}")
            print(f"  Result: {result}")

        except Exception as e:
            print(f"{Colors.ERROR}Execution error: {e}{Colors.RESET}")

    def cmd_ccce(self):
        """Show CCCE metrics"""
        vm = self.state.vm

        print(f"\n{Colors.BOLD}CCCE Metrics:{Colors.RESET}")
        print(f"  {Colors.NUMBER}Λ (Lambda){Colors.RESET}    = {vm.state.lambda_val:.6f}")
        print(f"  {Colors.ERROR}Γ (Gamma){Colors.RESET}     = {vm.state.gamma_val:.6f}")
        print(f"  {Colors.STRING}Φ (Phi){Colors.RESET}       = {vm.state.phi_iit:.6f}")
        print(f"  {Colors.OPERATOR}Ξ (Xi){Colors.RESET}        = {vm.state.xi_val:.6f}")

        # Sovereignty check
        if vm.state.xi_val >= 8.0:
            print(f"\n  {Colors.SUCCESS}★ SOVEREIGN{Colors.RESET}")
        else:
            progress = (vm.state.xi_val / 8.0) * 100
            print(f"\n  Sovereignty: {progress:.1f}%")

    def cmd_status(self):
        """Show VM status"""
        vm = self.state.vm

        print(f"\n{Colors.BOLD}VM Status:{Colors.RESET}")
        print(f"  State: {vm.state.state.value}")
        print(f"  τ (Epoch): {vm.state.tau}")

        if vm.organism:
            print(f"  Organism: {Colors.IDENTIFIER}{vm.organism.name}{Colors.RESET}")
        else:
            print(f"  Organism: {Colors.DIM}None{Colors.RESET}")

        print(f"\n{Colors.BOLD}Position (6D):{Colors.RESET}")
        print(f"  x={vm.state.x:.2f}, y={vm.state.y:.2f}, z={vm.state.z:.2f}")
        print(f"  θ={vm.state.theta:.2f}°, φ={vm.state.phi:.2f}°, τ={vm.state.tau}")

    def cmd_view(self):
        """View current source with syntax highlighting"""
        if not self.state.source:
            print(f"{Colors.WARNING}No source loaded{Colors.RESET}")
            return

        print(f"\n{Colors.DIM}─" * 60 + f"{Colors.RESET}")

        lines = self.state.source.split('\n')
        for i, line in enumerate(lines, 1):
            # Simple highlighting
            highlighted = line

            # Highlight keywords
            for keyword, color in KEYWORD_COLORS.items():
                if keyword in highlighted:
                    highlighted = highlighted.replace(keyword, f'{color}{keyword}{Colors.RESET}')

            # Highlight strings
            in_string = False
            chars = list(highlighted)
            result = []
            for char in chars:
                if char == '"':
                    if in_string:
                        result.append(f'"{Colors.RESET}')
                        in_string = False
                    else:
                        result.append(f'{Colors.STRING}"')
                        in_string = True
                else:
                    result.append(char)
            highlighted = ''.join(result)

            # Line number
            print(f"{Colors.DIM}{i:4d} │{Colors.RESET} {highlighted}")

        print(f"{Colors.DIM}─" * 60 + f"{Colors.RESET}")

    def cmd_edit(self):
        """Enter simple edit mode"""
        print(f"\n{Colors.INFO}Edit mode - Enter your organism code{Colors.RESET}")
        print(f"{Colors.DIM}Type 'END' on a new line to finish{Colors.RESET}")

        lines = []
        while True:
            try:
                line = input(f"{Colors.DIM}{len(lines)+1:4d} │{Colors.RESET} ")
                if line.strip() == 'END':
                    break
                lines.append(line)
            except KeyboardInterrupt:
                print(f"\n{Colors.WARNING}Edit cancelled{Colors.RESET}")
                return

        self.state.source = '\n'.join(lines)
        self.state.modified = True
        print(f"\n{Colors.SUCCESS}✓ Source updated ({len(lines)} lines){Colors.RESET}")

    def cmd_list(self):
        """List loaded genes and acts"""
        if not self.state.vm.organism:
            print(f"{Colors.WARNING}No organism loaded{Colors.RESET}")
            return

        org_dict = organism_to_dict(self.state.vm.organism)

        # List genes from agents
        agents = org_dict.get('agents', {})
        for agent_name, agent in agents.items():
            print(f"\n{Colors.KEYWORD}{agent_name}{Colors.RESET} ({agent.get('role')}):")
            genes = agent.get('genes', [])
            for gene in genes:
                expr = gene.get('expression', 1.0)
                trigger = gene.get('trigger', 'manual')
                print(f"  {Colors.IDENTIFIER}{gene['name']}{Colors.RESET} [expr={expr}, trigger={trigger}]")

        # List ACTs
        acts = org_dict.get('acts', {})
        if acts:
            print(f"\n{Colors.KEYWORD}ACTs:{Colors.RESET}")
            for name, act in acts.items():
                params = ', '.join([f"{p[0]}: {p[1]}" for p in act.get('params', [])])
                print(f"  {Colors.IDENTIFIER}{name}{Colors.RESET}({params})")

    async def process_command(self, cmd: str):
        """Process a command"""
        cmd = cmd.strip()

        if not cmd:
            return

        # Add to history
        self.state.command_history.append(cmd)

        # Parse command
        parts = cmd.split(maxsplit=1)
        command = parts[0].lower()
        args = parts[1] if len(parts) > 1 else None

        if command == ':quit' or command == ':q':
            self.running = False

        elif command == ':help' or command == ':h':
            print(self.HELP_TEXT)

        elif command == ':load' or command == ':l':
            if args:
                await self.cmd_load(args)
            else:
                print(f"{Colors.ERROR}Usage: :load <filename>{Colors.RESET}")

        elif command == ':save' or command == ':s':
            self.cmd_save(args)

        elif command == ':new':
            self.cmd_new()

        elif command == ':parse' or command == ':p':
            self.cmd_parse()

        elif command == ':run' or command == ':r':
            await self.cmd_run(args)

        elif command == ':ccce':
            self.cmd_ccce()

        elif command == ':status':
            self.cmd_status()

        elif command == ':list':
            self.cmd_list()

        elif command == ':view' or command == ':v':
            self.cmd_view()

        elif command == ':edit' or command == ':e':
            self.cmd_edit()

        elif command == ':clear':
            self.clear_screen()
            self.print_banner()

        else:
            # Try to evaluate as expression
            print(f"{Colors.WARNING}Unknown command: {command}{Colors.RESET}")
            print(f"Type {Colors.IDENTIFIER}:help{Colors.RESET} for available commands")

    async def run(self):
        """Main IDE loop"""
        self.clear_screen()
        self.print_banner()

        while self.running:
            try:
                cmd = self.print_prompt()
                await self.process_command(cmd)

            except KeyboardInterrupt:
                print(f"\n{Colors.INFO}Use :quit to exit{Colors.RESET}")

            except EOFError:
                break

        print(f"\n{Colors.INFO}Goodbye!{Colors.RESET}")


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    """Run the DNA-Lang IDE"""
    ide = DNALangIDE()

    # Check for file argument
    if len(sys.argv) > 1:
        filepath = sys.argv[1]
        asyncio.run(ide.cmd_load(filepath))

    # Run IDE
    asyncio.run(ide.run())


if __name__ == "__main__":
    main()
