"""
LaTeX Math Expression Parser

A comprehensive parser for LaTeX mathematical expressions that converts them into
an Abstract Syntax Tree (AST) and provides multiple output formats including
Unicode, ASCII, and HTML rendering.

Example usage:
    >>> from latexmath import parse, render_unicode
    >>> ast = parse(r"\\frac{1}{2} + \\sqrt{x^2}")
    >>> print(render_unicode(ast))
    1/2 + √(x²)
"""

from __future__ import annotations

import re
import enum
from dataclasses import dataclass, field
from typing import List, Optional, Union, Callable, Dict, Tuple, Any


# =============================================================================
# Token Types and Lexer
# =============================================================================

class TokenType(enum.Enum):
    """Token types for LaTeX math lexer."""
    # Literals
    NUMBER = "NUMBER"
    IDENTIFIER = "IDENTIFIER"
    TEXT = "TEXT"

    # Operators
    PLUS = "PLUS"
    MINUS = "MINUS"
    MULTIPLY = "MULTIPLY"
    DIVIDE = "DIVIDE"
    EQUALS = "EQUALS"

    # Delimiters
    LPAREN = "LPAREN"
    RPAREN = "RPAREN"
    LBRACKET = "LBRACKET"
    RBRACKET = "RBRACKET"
    LBRACE = "LBRACE"
    RBRACE = "RBRACE"

    # Special
    CARET = "CARET"          # ^
    UNDERSCORE = "UNDERSCORE"  # _
    BACKSLASH = "BACKSLASH"   # \
    AMPERSAND = "AMPERSAND"   # &
    NEWLINE = "NEWLINE"       # \\

    # Commands
    COMMAND = "COMMAND"

    # EOF
    EOF = "EOF"


@dataclass
class Token:
    """Represents a lexical token."""
    type: TokenType
    value: str
    position: int


class LexerError(Exception):
    """Raised when lexical analysis fails."""
    pass


class LatexMathLexer:
    """
    Lexer for LaTeX math expressions.

    Converts a raw LaTeX string into a sequence of tokens.
    """

    # Command patterns
    COMMANDS = {
        # Fractions
        r'\frac': 'FRAC',
        r'\dfrac': 'FRAC',
        r'\tfrac': 'FRAC',

        # Roots
        r'\sqrt': 'SQRT',
        r'\root': 'ROOT',

        # Sums and integrals
        r'\sum': 'SUM',
        r'\prod': 'PROD',
        r'\int': 'INT',
        r'\oint': 'OINT',
        r'\iint': 'IINT',
        r'\iiint': 'IIINT',

        # Limits
        r'\lim': 'LIM',
        r'\limsup': 'LIMSUP',
        r'\liminf': 'LIMINF',
        r'\to': 'TO',
        r'\rightarrow': 'TO',
        r'\longrightarrow': 'TO',

        # Greek letters (lowercase)
        r'\alpha': 'ALPHA',
        r'\beta': 'BETA',
        r'\gamma': 'GAMMA',
        r'\delta': 'DELTA',
        r'\epsilon': 'EPSILON',
        r'\varepsilon': 'VAREPSILON',
        r'\zeta': 'ZETA',
        r'\eta': 'ETA',
        r'\theta': 'THETA',
        r'\vartheta': 'VARTHETA',
        r'\iota': 'IOTA',
        r'\kappa': 'KAPPA',
        r'\lambda': 'LAMBDA',
        r'\mu': 'MU',
        r'\nu': 'NU',
        r'\xi': 'XI',
        r'\omicron': 'OMICRON',
        r'\pi': 'PI',
        r'\varpi': 'VARPI',
        r'\rho': 'RHO',
        r'\varrho': 'VARRHO',
        r'\sigma': 'SIGMA',
        r'\varsigma': 'VARSIGMA',
        r'\tau': 'TAU',
        r'\upsilon': 'UPSILON',
        r'\phi': 'PHI',
        r'\varphi': 'VARPHI',
        r'\chi': 'CHI',
        r'\psi': 'PSI',
        r'\omega': 'OMEGA',

        # Greek letters (uppercase)
        r'\Gamma': 'GAMMA_U',
        r'\Delta': 'DELTA_U',
        r'\Theta': 'THETA_U',
        r'\Lambda': 'LAMBDA_U',
        r'\Xi': 'XI_U',
        r'\Pi': 'PI_U',
        r'\Sigma': 'SIGMA_U',
        r'\Upsilon': 'UPSILON_U',
        r'\Phi': 'PHI_U',
        r'\Psi': 'PSI_U',
        r'\Omega': 'OMEGA_U',

        # Common symbols
        r'\infty': 'INFINITY',
        r'\infty': 'INFINITY',
        r'\pm': 'PLUSMINUS',
        r'\mp': 'MINUSPLUS',
        r'\times': 'TIMES',
        r'\div': 'DIVIDE',
        r'\cdot': 'CDOT',
        r'\ldots': 'LDOTS',
        r'\cdots': 'CDOTS',
        r'\vdots': 'VDOTS',
        r'\ddots': 'DDOTS',

        # Relations
        r'\leq': 'LEQ',
        r'\le': 'LEQ',
        r'\geq': 'GEQ',
        r'\ge': 'GEQ',
        r'\neq': 'NEQ',
        r'\ne': 'NEQ',
        r'\approx': 'APPROX',
        r'\equiv': 'EQUIV',
        r'\sim': 'SIM',
        r'\simeq': 'SIMEQ',
        r'\propto': 'PROPTO',
        r'\perp': 'PERP',
        r'\parallel': 'PARALLEL',

        # Arrows
        r'\leftarrow': 'LEFTARROW',
        r'\Leftarrow': 'LEFTARROW_D',
        r'\rightarrow': 'RIGHTARROW',
        r'\Rightarrow': 'RIGHTARROW_D',
        r'\leftrightarrow': 'LEFTRIGHTARROW',
        r'\Leftrightarrow': 'LEFTRIGHTARROW_D',
        r'\uparrow': 'UPARROW',
        r'\Uparrow': 'UPARROW_D',
        r'\downarrow': 'DOWNARROW',
        r'\Downarrow': 'DOWNARROW_D',

        # Sets
        r'\in': 'IN',
        r'\notin': 'NOTIN',
        r'\subset': 'SUBSET',
        r'\subseteq': 'SUBSETEQ',
        r'\supset': 'SUPSET',
        r'\supseteq': 'SUPSETEQ',
        r'\cup': 'CUP',
        r'\cap': 'CAP',
        r'\setminus': 'SETMINUS',
        r'\emptyset': 'EMPTYSET',
        r'\varnothing': 'EMPTYSET',

        # Logic
        r'\forall': 'FORALL',
        r'\exists': 'EXISTS',
        r'\nexists': 'NEXISTS',
        r'\neg': 'NEG',
        r'\wedge': 'WEDGE',
        r'\vee': 'VEE',
        r'\Rightarrow': 'IMPLIES',
        r'\Leftrightarrow': 'IFF',

        # Delimiter sizing
        r'\left': 'LEFT',
        r'\right': 'RIGHT',
        r'\bigl': 'BIGL',
        r'\bigr': 'BIGR',
        r'\Bigl': 'BIGL2',
        r'\Bigr': 'BIGR2',
        r'\biggl': 'BIGL3',
        r'\biggr': 'BIGR3',
        r'\Biggl': 'BIGL4',
        r'\Biggr': 'BIGR4',

        # Functions
        r'\sin': 'SIN',
        r'\cos': 'COS',
        r'\tan': 'TAN',
        r'\cot': 'COT',
        r'\sec': 'SEC',
        r'\csc': 'CSC',
        r'\arcsin': 'ARCSIN',
        r'\arccos': 'ARCCOS',
        r'\arctan': 'ARCTAN',
        r'\sinh': 'SINH',
        r'\cosh': 'COSH',
        r'\tanh': 'TANH',
        r'\log': 'LOG',
        r'\ln': 'LN',
        r'\exp': 'EXP',
        r'\det': 'DET',
        r'\deg': 'DEG',
        r'\dim': 'DIM',
        r'\gcd': 'GCD',
        r'\min': 'MIN',
        r'\max': 'MAX',
        r'\sup': 'SUP',
        r'\inf': 'INF',
        r'\arg': 'ARG',
        r'\ker': 'KER',
        r'\hom': 'HOM',
        r'\Im': 'IMAG',
        r'\Re': 'REAL',

        # Accents
        r'\hat': 'HAT',
        r'\widehat': 'HAT',
        r'\tilde': 'TILDE',
        r'\widetilde': 'TILDE',
        r'\bar': 'BAR',
        r'\overline': 'BAR',
        r'\vec': 'VEC',
        r'\overrightarrow': 'VEC',
        r'\dot': 'DOT',
        r'\ddot': 'DDOT',

        # Fonts
        r'\mathbf': 'MATHBF',
        r'\mathbb': 'MATHBB',
        r'\mathcal': 'MATHCAL',
        r'\mathfrak': 'MATHFRAK',
        r'\mathsf': 'MATHSF',
        r'\mathtt': 'MATHTT',
        r'\mathrm': 'MATHRM',
        r'\mathit': 'MATHIT',

        # Spacing
        r'\,': 'THINSPACE',
        r'\:': 'MEDSPACE',
        r'\;': 'THICKSPACE',
        r'\!': 'NEGSPACE',
        r'\ ': 'SPACE',
        r'\\': 'NEWLINE',
        r'\quad': 'QUAD',
        r'\qquad': 'QQUAD',

        # Text
        r'\text': 'TEXT',
        r'\mathrm': 'MATHRM',

        # Operators
        r'\mod': 'MOD',
        r'\bmod': 'MOD',
        r'\pmod': 'PMOD',

        # Binomial
        r'\binom': 'BINOM',
        r'\dbinom': 'BINOM',
        r'\tbinom': 'BINOM',

        # Matrices
        r'\begin': 'BEGIN',
        r'\end': 'END',
        r'\matrix': 'MATRIX',
        r'\pmatrix': 'PMATRIX',
        r'\bmatrix': 'BMATRIX',
        r'\Bmatrix': 'BBMATRIX',
        r'\vmatrix': 'VMATRIX',
        r'\Vmatrix': 'VVMATRIX',
        r'\array': 'ARRAY',

        # Cases
        r'\cases': 'CASES',

        # Over/Under
        r'\over': 'OVER',
        r'\atop': 'ATOP',
        r'\above': 'ABOVE',

        # Other
        r'\prime': 'PRIME',
        r'\angle': 'ANGLE',
        r'\triangle': 'TRIANGLE',
        r'\nabla': 'NABLA',
        r'\partial': 'PARTIAL',
        r'\hbar': 'HBAR',
        r'\ell': 'ELL',
        r'\wp': 'WP',
        r'\Im': 'IM',
        r'\Re': 'RE',
        r'\dots': 'DOTS',
        r'\cdots': 'CDOTS',
        r'\vdots': 'VDOTS',
        r'\ddots': 'DDOTS',
    }

    def __init__(self, text: str):
        """Initialize lexer with input text."""
        self.text = text
        self.pos = 0
        self.length = len(text)

    def error(self, msg: str) -> None:
        """Raise a lexer error with context."""
        start = max(0, self.pos - 10)
        end = min(self.length, self.pos + 10)
        context = self.text[start:end]
        pointer = ' ' * (self.pos - start) + '^'
        raise LexerError(f"{msg} at position {self.pos}:\n{context}\n{pointer}")

    def peek(self, offset: int = 0) -> str:
        """Peek at character at current position + offset."""
        pos = self.pos + offset
        if pos >= self.length:
            return '\0'
        return self.text[pos]

    def advance(self) -> str:
        """Get current character and advance position."""
        ch = self.peek()
        self.pos += 1
        return ch

    def skip_whitespace(self) -> None:
        """Skip whitespace characters."""
        while self.peek() in ' \t\r\n':
            self.advance()

    def read_number(self) -> Token:
        """Read a numeric literal."""
        start = self.pos
        value = ''

        # Integer part
        while self.peek().isdigit():
            value += self.advance()

        # Decimal part
        if self.peek() == '.' and self.peek(1).isdigit():
            value += self.advance()  # '.'
            while self.peek().isdigit():
                value += self.advance()

        # Scientific notation
        if self.peek() in 'eE' and (self.peek(1).isdigit() or self.peek(1) in '+-'):
            value += self.advance()  # 'e' or 'E'
            if self.peek() in '+-':
                value += self.advance()
            while self.peek().isdigit():
                value += self.advance()

        return Token(TokenType.NUMBER, value, start)

    def read_identifier(self) -> Token:
        """Read an identifier (variable name)."""
        start = self.pos
        value = ''

        while self.peek().isalnum() or self.peek() == '_':
            value += self.advance()

        return Token(TokenType.IDENTIFIER, value, start)

    def read_command(self) -> Token:
        """Read a LaTeX command (backslash followed by name)."""
        start = self.pos
        self.advance()  # skip backslash

        value = '\\'

        # Special case: backslash followed by non-letter
        if not self.peek().isalpha():
            value += self.advance()
            return Token(TokenType.COMMAND, value, start)

        # Read command name
        while self.peek().isalpha():
            value += self.advance()

        return Token(TokenType.COMMAND, value, start)

    def read_text(self) -> Token:
        """Read text content inside braces after \text command."""
        start = self.pos
        value = ''

        # Skip opening brace
        if self.peek() == '{':
            self.advance()

        # Read until closing brace
        brace_depth = 1
        while brace_depth > 0 and self.peek() != '\0':
            ch = self.advance()
            if ch == '{':
                brace_depth += 1
            elif ch == '}':
                brace_depth -= 1
                if brace_depth == 0:
                    break
            else:
                value += ch

        return Token(TokenType.TEXT, value, start)

    def get_next_token(self) -> Token:
        """Get the next token from the input."""
        self.skip_whitespace()

        if self.pos >= self.length:
            return Token(TokenType.EOF, '', self.pos)

        start = self.pos
        ch = self.peek()

        # Numbers
        if ch.isdigit():
            return self.read_number()

        # Identifiers
        if ch.isalpha():
            return self.read_identifier()

        # Commands (backslash)
        if ch == '\\':
            return self.read_command()

        # Single character tokens
        self.advance()

        if ch == '+':
            return Token(TokenType.PLUS, ch, start)
        if ch == '-':
            return Token(TokenType.MINUS, ch, start)
        if ch == '*':
            return Token(TokenType.MULTIPLY, ch, start)
        if ch == '/':
            return Token(TokenType.DIVIDE, ch, start)
        if ch == '=':
            return Token(TokenType.EQUALS, ch, start)
        if ch == '^':
            return Token(TokenType.CARET, ch, start)
        if ch == '_':
            return Token(TokenType.UNDERSCORE, ch, start)
        if ch == '&':
            return Token(TokenType.AMPERSAND, ch, start)
        if ch == '(':
            return Token(TokenType.LPAREN, ch, start)
        if ch == ')':
            return Token(TokenType.RPAREN, ch, start)
        if ch == '[':
            return Token(TokenType.LBRACKET, ch, start)
        if ch == ']':
            return Token(TokenType.RBRACKET, ch, start)
        if ch == '{':
            return Token(TokenType.LBRACE, ch, start)
        if ch == '}':
            return Token(TokenType.RBRACE, ch, start)

        # Unknown character
        return Token(TokenType.IDENTIFIER, ch, start)

    def tokenize(self) -> List[Token]:
        """Tokenize the entire input and return list of tokens."""
        tokens = []
        while True:
            token = self.get_next_token()
            tokens.append(token)
            if token.type == TokenType.EOF:
                break
        return tokens


# =============================================================================
# AST Node Types
# =============================================================================

@dataclass
class NumberNode:
    """AST node for numeric literals."""
    value: str

@dataclass
class IdentifierNode:
    """AST node for identifiers (variables, functions)."""
    name: str

@dataclass
class TextNode:
    """AST node for text content."""
    content: str

@dataclass
class BinaryOpNode:
    """AST node for binary operations."""
    op: str
    left: ASTNode
    right: ASTNode

@dataclass
class UnaryOpNode:
    """AST node for unary operations."""
    op: str
    operand: ASTNode

@dataclass
class FractionNode:
    """AST node for fractions."""
    numerator: ASTNode
    denominator: ASTNode

@dataclass
class SuperscriptNode:
    """AST node for superscripts."""
    base: ASTNode
    exponent: ASTNode

@dataclass
class SubscriptNode:
    """AST node for subscripts."""
    base: ASTNode
    index: ASTNode

@dataclass
class SubSupNode:
    """AST node for combined subscript and superscript."""
    base: ASTNode
    subscript: Optional[ASTNode]
    superscript: Optional[ASTNode]

@dataclass
class RootNode:
    """AST node for roots (square root, nth root)."""
    radicand: ASTNode
    index: Optional[ASTNode] = None

@dataclass
class DelimitedNode:
    """AST node for delimited expressions."""
    left_delim: str
    right_delim: str
    content: ASTNode
    size: Optional[str] = None

@dataclass
class FunctionNode:
    """AST node for function calls."""
    name: str
    argument: Optional[ASTNode] = None

@dataclass
class GreekLetterNode:
    """AST node for Greek letters."""
    letter: str
    variant: Optional[str] = None

@dataclass
class SymbolNode:
    """AST node for special symbols."""
    symbol: str

@dataclass
class AccentNode:
    """AST node for accented expressions."""
    accent: str
    base: ASTNode

@dataclass
class MatrixNode:
    """AST node for matrices."""
    rows: List[List[ASTNode]]
    matrix_type: str = "matrix"  # matrix, pmatrix, bmatrix, etc.

@dataclass
class CasesNode:
    """AST node for cases expressions."""
    cases: List[Tuple[ASTNode, ASTNode]]

@dataclass
class SumNode:
    """AST node for summation."""
    body: ASTNode
    lower: Optional[ASTNode] = None
    upper: Optional[ASTNode] = None

@dataclass
class ProdNode:
    """AST node for product."""
    body: ASTNode
    lower: Optional[ASTNode] = None
    upper: Optional[ASTNode] = None

@dataclass
class IntegralNode:
    """AST node for integrals."""
    body: ASTNode
    lower: Optional[ASTNode] = None
    upper: Optional[ASTNode] = None
    is_oint: bool = False

@dataclass
class LimitNode:
    """AST node for limits."""
    body: ASTNode
    variable: ASTNode
    approaches: ASTNode

@dataclass
class BinomialNode:
    """AST node for binomial coefficients."""
    n: ASTNode
    k: ASTNode

@dataclass
class SequenceNode:
    """AST node for a sequence of expressions."""
    expressions: List[ASTNode]

# Type alias for all AST node types
ASTNode = Union[
    NumberNode, IdentifierNode, TextNode, BinaryOpNode, UnaryOpNode,
    FractionNode, SuperscriptNode, SubscriptNode, SubSupNode, RootNode,
    DelimitedNode, FunctionNode, GreekLetterNode, SymbolNode, AccentNode,
    MatrixNode, CasesNode, SumNode, ProdNode, IntegralNode, LimitNode,
    BinomialNode, SequenceNode
]


# =============================================================================
# Parser
# =============================================================================

class ParseError(Exception):
    """Raised when parsing fails."""
    pass


class LatexMathParser:
    """
    Parser for LaTeX math expressions.

    Converts a sequence of tokens into an Abstract Syntax Tree (AST).
    Uses recursive descent parsing with operator precedence.
    """

    def __init__(self, tokens: List[Token]):
        """Initialize parser with token list."""
        self.tokens = tokens
        self.pos = 0

        # Greek letter mapping
        self.greek_map = {
            # Lowercase
            r'\alpha': 'alpha',
            r'\beta': 'beta',
            r'\gamma': 'gamma',
            r'\delta': 'delta',
            r'\epsilon': 'epsilon',
            r'\varepsilon': 'varepsilon',
            r'\zeta': 'zeta',
            r'\eta': 'eta',
            r'\theta': 'theta',
            r'\vartheta': 'vartheta',
            r'\iota': 'iota',
            r'\kappa': 'kappa',
            r'\lambda': 'lambda',
            r'\mu': 'mu',
            r'\nu': 'nu',
            r'\xi': 'xi',
            r'\omicron': 'omicron',
            r'\pi': 'pi',
            r'\varpi': 'varpi',
            r'\rho': 'rho',
            r'\varrho': 'varrho',
            r'\sigma': 'sigma',
            r'\varsigma': 'varsigma',
            r'\tau': 'tau',
            r'\upsilon': 'upsilon',
            r'\phi': 'phi',
            r'\varphi': 'varphi',
            r'\chi': 'chi',
            r'\psi': 'psi',
            r'\omega': 'omega',
            # Uppercase
            r'\Gamma': 'Gamma',
            r'\Delta': 'Delta',
            r'\Theta': 'Theta',
            r'\Lambda': 'Lambda',
            r'\Xi': 'Xi',
            r'\Pi': 'Pi',
            r'\Sigma': 'Sigma',
            r'\Upsilon': 'Upsilon',
            r'\Phi': 'Phi',
            r'\Psi': 'Psi',
            r'\Omega': 'Omega',
        }

        # Special symbol mapping
        self.symbol_map = {
            r'\infty': 'infty',
            r'\pm': 'pm',
            r'\mp': 'mp',
            r'\times': 'times',
            r'\div': 'div',
            r'\cdot': 'cdot',
            r'\ldots': 'ldots',
            r'\cdots': 'cdots',
            r'\vdots': 'vdots',
            r'\ddots': 'ddots',
            r'\leq': 'leq',
            r'\le': 'leq',
            r'\geq': 'geq',
            r'\ge': 'geq',
            r'\neq': 'neq',
            r'\ne': 'neq',
            r'\approx': 'approx',
            r'\equiv': 'equiv',
            r'\sim': 'sim',
            r'\simeq': 'simeq',
            r'\propto': 'propto',
            r'\perp': 'perp',
            r'\parallel': 'parallel',
            r'\leftarrow': 'leftarrow',
            r'\Leftarrow': 'Leftarrow',
            r'\rightarrow': 'rightarrow',
            r'\Rightarrow': 'Rightarrow',
            r'\leftrightarrow': 'leftrightarrow',
            r'\Leftrightarrow': 'Leftrightarrow',
            r'\uparrow': 'uparrow',
            r'\Uparrow': 'Uparrow',
            r'\downarrow': 'downarrow',
            r'\Downarrow': 'Downarrow',
            r'\in': 'in',
            r'\notin': 'notin',
            r'\subset': 'subset',
            r'\subseteq': 'subseteq',
            r'\supset': 'supset',
            r'\supseteq': 'supseteq',
            r'\cup': 'cup',
            r'\cap': 'cap',
            r'\setminus': 'setminus',
            r'\emptyset': 'emptyset',
            r'\varnothing': 'varnothing',
            r'\forall': 'forall',
            r'\exists': 'exists',
            r'\nexists': 'nexists',
            r'\neg': 'neg',
            r'\wedge': 'wedge',
            r'\vee': 'vee',
            r'\partial': 'partial',
            r'\nabla': 'nabla',
            r'\hbar': 'hbar',
            r'\ell': 'ell',
            r'\wp': 'wp',
            r'\Im': 'Im',
            r'\Re': 'Re',
            r'\prime': 'prime',
            r'\angle': 'angle',
            r'\triangle': 'triangle',
            r'\dots': 'dots',
        }

        # Function names
        self.functions = {
            r'\sin', r'\cos', r'\tan', r'\cot', r'\sec', r'\csc',
            r'\arcsin', r'\arccos', r'\arctan',
            r'\sinh', r'\cosh', r'\tanh',
            r'\log', r'\ln', r'\exp',
            r'\det', r'\deg', r'\dim', r'\gcd',
            r'\min', r'\max', r'\sup', r'\inf',
            r'\arg', r'\ker', r'\hom',
        }

        # Accents
        self.accents = {
            r'\hat': 'hat',
            r'\widehat': 'hat',
            r'\tilde': 'tilde',
            r'\widetilde': 'tilde',
            r'\bar': 'bar',
            r'\overline': 'bar',
            r'\vec': 'vec',
            r'\overrightarrow': 'vec',
            r'\dot': 'dot',
            r'\ddot': 'ddot',
        }

    def error(self, msg: str) -> None:
        """Raise a parse error."""
        token = self.current()
        raise ParseError(f"{msg} at position {token.position} (got {token.value!r})")

    def current(self) -> Token:
        """Get the current token."""
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return self.tokens[-1]  # EOF token

    def peek(self, offset: int = 0) -> Token:
        """Peek at token at current position + offset."""
        pos = self.pos + offset
        if pos < len(self.tokens):
            return self.tokens[pos]
        return self.tokens[-1]

    def advance(self) -> Token:
        """Get current token and advance position."""
        token = self.current()
        if self.pos < len(self.tokens) - 1:
            self.pos += 1
        return token

    def expect(self, token_type: TokenType) -> Token:
        """Expect a specific token type."""
        token = self.current()
        if token.type != token_type:
            self.error(f"Expected {token_type.value}")
        return self.advance()

    def match(self, *token_types: TokenType) -> bool:
        """Check if current token matches any of the given types."""
        return self.current().type in token_types

    def match_command(self, *commands: str) -> bool:
        """Check if current token is a specific command."""
        token = self.current()
        if token.type != TokenType.COMMAND:
            return False
        return token.value in commands

    def parse(self) -> ASTNode:
        """Parse the entire expression and return the AST."""
        result = self.parse_expression()
        if self.current().type != TokenType.EOF:
            self.error("Unexpected token after end of expression")
        return result

    def parse_expression(self) -> ASTNode:
        """Parse an expression (lowest precedence)."""
        return self.parse_equality()

    def parse_equality(self) -> ASTNode:
        """Parse equality/inequality expressions."""
        left = self.parse_comparison()

        while self.match(TokenType.EQUALS) or self.current().type == TokenType.COMMAND:
            if self.match(TokenType.EQUALS):
                self.advance()
                right = self.parse_comparison()
                left = BinaryOpNode('=', left, right)
            elif self.match_command(r'\neq', r'\ne'):
                self.advance()
                right = self.parse_comparison()
                left = BinaryOpNode('neq', left, right)
            else:
                break

        return left

    def parse_comparison(self) -> ASTNode:
        """Parse comparison expressions."""
        left = self.parse_additive()

        comparison_ops = {
            r'\leq': 'leq', r'\le': 'leq',
            r'\geq': 'geq', r'\ge': 'geq',
            r'\approx': 'approx',
            r'\equiv': 'equiv',
            r'\sim': 'sim',
            r'\simeq': 'simeq',
            r'\propto': 'propto',
            r'\subset': 'subset',
            r'\subseteq': 'subseteq',
            r'\supset': 'supset',
            r'\supseteq': 'supseteq',
            r'\in': 'in',
            r'\notin': 'notin',
        }

        while self.current().type == TokenType.COMMAND:
            cmd = self.current().value
            if cmd in comparison_ops:
                self.advance()
                right = self.parse_additive()
                left = BinaryOpNode(comparison_ops[cmd], left, right)
            else:
                break

        return left

    def parse_additive(self) -> ASTNode:
        """Parse addition and subtraction."""
        left = self.parse_multiplicative()

        while self.match(TokenType.PLUS, TokenType.MINUS):
            op = '+' if self.current().type == TokenType.PLUS else '-'
            self.advance()
            right = self.parse_multiplicative()
            left = BinaryOpNode(op, left, right)

        return left

    def parse_multiplicative(self) -> ASTNode:
        """Parse multiplication and division."""
        left = self.parse_unary()

        while True:
            if self.match(TokenType.MULTIPLY, TokenType.DIVIDE):
                op = '*' if self.current().type == TokenType.MULTIPLY else '/'
                self.advance()
                right = self.parse_unary()
                left = BinaryOpNode(op, left, right)
            elif self.match_command(r'\times', r'\div', r'\cdot', r'\cdotp'):
                cmd = self.current().value
                self.advance()
                right = self.parse_unary()
                op = {'\\times': '*', '\\div': '/', '\\cdot': '*', '\\cdotp': '*'}.get(cmd, '*')
                left = BinaryOpNode(op, left, right)
            else:
                break

        return left

    def parse_unary(self) -> ASTNode:
        """Parse unary expressions."""
        if self.match(TokenType.PLUS):
            self.advance()
            return UnaryOpNode('+', self.parse_unary())

        if self.match(TokenType.MINUS):
            self.advance()
            return UnaryOpNode('-', self.parse_unary())

        if self.match_command(r'\neg'):
            self.advance()
            return UnaryOpNode('neg', self.parse_unary())

        return self.parse_postfix()

    def parse_postfix(self) -> ASTNode:
        """Parse postfix expressions (superscripts, subscripts)."""
        base = self.parse_primary()

        while True:
            if self.match(TokenType.CARET, TokenType.UNDERSCORE):
                # Handle both subscript and superscript
                subscript = None
                superscript = None

                if self.match(TokenType.UNDERSCORE):
                    self.advance()
                    subscript = self.parse_script_argument()

                if self.match(TokenType.CARET):
                    self.advance()
                    superscript = self.parse_script_argument()

                # Check again for subscript (if we got superscript first)
                if self.match(TokenType.UNDERSCORE) and subscript is None:
                    self.advance()
                    subscript = self.parse_script_argument()

                if subscript is not None and superscript is not None:
                    base = SubSupNode(base, subscript, superscript)
                elif subscript is not None:
                    base = SubscriptNode(base, subscript)
                elif superscript is not None:
                    base = SuperscriptNode(base, superscript)

            elif self.match_command(r'\prime'):
                self.advance()
                base = SuperscriptNode(base, SymbolNode('prime'))
            elif self.match(TokenType.APOSTROPHE):
                self.advance()
                base = SuperscriptNode(base, SymbolNode('prime'))
            else:
                break

        return base

    def parse_script_argument(self) -> ASTNode:
        """Parse an argument for subscript/superscript."""
        if self.match(TokenType.LBRACE):
            self.advance()
            expr = self.parse_expression()
            self.expect(TokenType.RBRACE)
            return expr
        else:
            # Single token argument
            return self.parse_primary()

    def parse_primary(self) -> ASTNode:
        """Parse primary expressions."""
        token = self.current()

        # Numbers
        if token.type == TokenType.NUMBER:
            self.advance()
            return NumberNode(token.value)

        # Identifiers
        if token.type == TokenType.IDENTIFIER:
            self.advance()
            return IdentifierNode(token.value)

        # Commands
        if token.type == TokenType.COMMAND:
            return self.parse_command()

        # Parenthesized expressions
        if token.type == TokenType.LPAREN:
            return self.parse_delimited()

        if token.type == TokenType.LBRACKET:
            return self.parse_delimited()

        # Braced expressions
        if token.type == TokenType.LBRACE:
            self.advance()
            expr = self.parse_expression()
            self.expect(TokenType.RBRACE)
            return expr

        self.error(f"Unexpected token: {token.value}")

    def parse_command(self) -> ASTNode:
        """Parse a LaTeX command."""
        cmd = self.current().value

        # Greek letters
        if cmd in self.greek_map:
            self.advance()
            return GreekLetterNode(self.greek_map[cmd])

        # Special symbols
        if cmd in self.symbol_map:
            self.advance()
            return SymbolNode(self.symbol_map[cmd])

        # Functions
        if cmd in self.functions:
            self.advance()
            # Check if function has an argument
            arg = None
            if not self.match(TokenType.EOF) and not self.match(
                TokenType.PLUS, TokenType.MINUS, TokenType.MULTIPLY, TokenType.DIVIDE,
                TokenType.EQUALS, TokenType.CARET, TokenType.UNDERSCORE,
                TokenType.RPAREN, TokenType.RBRACKET, TokenType.RBRACE
            ):
                arg = self.parse_primary()
            return FunctionNode(cmd[1:], arg)  # Remove backslash

        # Fractions
        if cmd in (r'\frac', r'\dfrac', r'\tfrac'):
            return self.parse_fraction()

        # Roots
        if cmd == r'\sqrt':
            return self.parse_root()

        # Sums
        if cmd == r'\sum':
            return self.parse_sum()

        # Products
        if cmd == r'\prod':
            return self.parse_prod()

        # Integrals
        if cmd in (r'\int', r'\oint', r'\iint', r'\iiint'):
            return self.parse_integral()

        # Limits
        if cmd == r'\lim':
            return self.parse_limit()

        # Binomial coefficients
        if cmd in (r'\binom', r'\dbinom', r'\tbinom'):
            return self.parse_binomial()

        # Matrices
        if cmd == r'\begin':
            return self.parse_environment()

        # Accents
        if cmd in self.accents:
            self.advance()
            base = self.parse_primary()
            return AccentNode(self.accents[cmd], base)

        # Text
        if cmd == r'\text':
            self.advance()
            self.expect(TokenType.LBRACE)
            content = ""
            while not self.match(TokenType.RBRACE) and not self.match(TokenType.EOF):
                content += self.current().value
                self.advance()
            self.expect(TokenType.RBRACE)
            return TextNode(content)

        # Left/Right delimiters
        if cmd == r'\left':
            return self.parse_sized_delimited()

        # Font commands
        if cmd in (r'\mathbf', r'\mathbb', r'\mathcal', r'\mathfrak', r'\mathsf', r'\mathtt', r'\mathrm', r'\mathit'):
            self.advance()
            arg = self.parse_script_argument()
            return UnaryOpNode(cmd[1:], arg)

        # Spacing commands (skip them)
        if cmd in (r'\,', r'\:', r'\;', r'\!', r'\ ', r'\quad', r'\qquad'):
            self.advance()
            return self.parse_primary()

        # Cases
        if cmd == r'\cases':
            return self.parse_cases()

        # Dots
        if cmd in (r'\ldots', r'\cdots', r'\vdots', r'\ddots'):
            self.advance()
            return SymbolNode(cmd[2:])  # Remove \

        # Generic command
        self.advance()
        return SymbolNode(cmd[1:])  # Remove backslash

    def parse_fraction(self) -> ASTNode:
        """Parse a fraction."""
        self.advance()  # Skip \frac

        # Parse numerator
        self.expect(TokenType.LBRACE)
        num = self.parse_expression()
        self.expect(TokenType.RBRACE)

        # Parse denominator
        self.expect(TokenType.LBRACE)
        den = self.parse_expression()
        self.expect(TokenType.RBRACE)

        return FractionNode(num, den)

    def parse_root(self) -> ASTNode:
        """Parse a root expression."""
        self.advance()  # Skip \sqrt

        # Check for optional index
        index = None
        if self.match(TokenType.LBRACKET):
            self.advance()
            index = self.parse_expression()
            self.expect(TokenType.RBRACKET)

        # Parse radicand
        if self.match(TokenType.LBRACE):
            self.advance()
            radicand = self.parse_expression()
            self.expect(TokenType.RBRACE)
        else:
            radicand = self.parse_primary()

        return RootNode(radicand, index)

    def parse_sum(self) -> ASTNode:
        """Parse a summation."""
        self.advance()  # Skip \sum

        # Parse subscript (lower bound)
        lower = None
        if self.match(TokenType.UNDERSCORE):
            self.advance()
            lower = self.parse_script_argument()

        # Parse superscript (upper bound)
        upper = None
        if self.match(TokenType.CARET):
            self.advance()
            upper = self.parse_script_argument()

        # Parse body
        body = self.parse_primary()

        return SumNode(body, lower, upper)

    def parse_prod(self) -> ASTNode:
        """Parse a product."""
        self.advance()  # Skip \prod

        # Parse subscript (lower bound)
        lower = None
        if self.match(TokenType.UNDERSCORE):
            self.advance()
            lower = self.parse_script_argument()

        # Parse superscript (upper bound)
        upper = None
        if self.match(TokenType.CARET):
            self.advance()
            upper = self.parse_script_argument()

        # Parse body
        body = self.parse_primary()

        return ProdNode(body, lower, upper)

    def parse_integral(self) -> ASTNode:
        """Parse an integral."""
        cmd = self.current().value
        is_oint = cmd == r'\oint'
        self.advance()

        # Parse subscript (lower bound)
        lower = None
        if self.match(TokenType.UNDERSCORE):
            self.advance()
            lower = self.parse_script_argument()

        # Parse superscript (upper bound)
        upper = None
        if self.match(TokenType.CARET):
            self.advance()
            upper = self.parse_script_argument()

        # Parse body
        body = self.parse_primary()

        return IntegralNode(body, lower, upper, is_oint)

    def parse_limit(self) -> ASTNode:
        """Parse a limit expression."""
        self.advance()  # Skip \lim

        # Parse subscript
        self.expect(TokenType.UNDERSCORE)
        subscript = self.parse_script_argument()

        # Parse body
        body = self.parse_primary()

        return LimitNode(body, IdentifierNode('x'), subscript)

    def parse_binomial(self) -> ASTNode:
        """Parse a binomial coefficient."""
        self.advance()  # Skip \binom

        # Parse n
        self.expect(TokenType.LBRACE)
        n = self.parse_expression()
        self.expect(TokenType.RBRACE)

        # Parse k
        self.expect(TokenType.LBRACE)
        k = self.parse_expression()
        self.expect(TokenType.RBRACE)

        return BinomialNode(n, k)

    def parse_delimited(self) -> ASTNode:
        """Parse a delimited expression."""
        open_token = self.current()
        self.advance()

        content = self.parse_expression()

        # Expect matching close delimiter
        if open_token.type == TokenType.LPAREN:
            self.expect(TokenType.RPAREN)
            return DelimitedNode('(', ')', content)
        elif open_token.type == TokenType.LBRACKET:
            self.expect(TokenType.RBRACKET)
            return DelimitedNode('[', ']', content)

        self.error(f"Unexpected delimiter: {open_token.value}")

    def parse_sized_delimited(self) -> ASTNode:
        """Parse a sized delimited expression."""
        self.advance()  # Skip \left

        # Get left delimiter
        left = self.current().value
        if left.startswith('\\'):
            left = left[1:]
        self.advance()

        content = self.parse_expression()

        # Expect \right
        if not self.match_command(r'\right'):
            self.error("Expected \\right")
        self.advance()

        # Get right delimiter
        right = self.current().value
        if right.startswith('\\'):
            right = right[1:]
        self.advance()

        return DelimitedNode(left, right, content, 'auto')

    def parse_environment(self) -> ASTNode:
        """Parse a LaTeX environment (matrix, cases, etc.)."""
        self.advance()  # Skip \begin
        self.expect(TokenType.LBRACE)
        env_name = self.current().value
        self.advance()
        self.expect(TokenType.RBRACE)

        if 'matrix' in env_name.lower() or env_name in ('matrix', 'pmatrix', 'bmatrix', 'Bmatrix', 'vmatrix', 'Vmatrix'):
            return self.parse_matrix(env_name)
        elif env_name == 'cases':
            return self.parse_cases()
        elif env_name == 'array':
            return self.parse_array()

        self.error(f"Unknown environment: {env_name}")

    def parse_matrix(self, matrix_type: str) -> ASTNode:
        """Parse a matrix environment."""
        rows = []
        current_row = []

        while not self.match_command(r'\end'):
            if self.match(TokenType.AMPERSAND):
                self.advance()
                continue
            elif self.match(TokenType.COMMAND) and self.current().value == r'\\':
                self.advance()
                if current_row:
                    rows.append(current_row)
                    current_row = []
                continue
            elif self.match(TokenType.NEWLINE):
                self.advance()
                if current_row:
                    rows.append(current_row)
                    current_row = []
                continue
            elif self.match(TokenType.EOF):
                break

            cell = self.parse_expression()
            current_row.append(cell)

        # Don't forget the last row
        if current_row:
            rows.append(current_row)

        # Expect \end
        self.expect_command(r'\end')
        self.expect(TokenType.LBRACE)
        end_name = self.current().value
        self.advance()
        self.expect(TokenType.RBRACE)

        return MatrixNode(rows, matrix_type)

    def parse_cases(self) -> ASTNode:
        """Parse a cases expression."""
        self.advance()  # Skip \cases or we're already past \begin{cases}

        cases = []

        while not self.match_command(r'\end') and not self.match(TokenType.EOF):
            # Parse value
            value = self.parse_expression()

            # Expect & separator
            if self.match(TokenType.AMPERSAND):
                self.advance()
            else:
                # Maybe we're in a simple cases without &
                cases.append((value, None))
                if self.match(TokenType.COMMAND) and self.current().value == r'\\':
                    self.advance()
                continue

            # Parse condition
            condition = self.parse_expression()
            cases.append((value, condition))

            # Handle line break
            if self.match(TokenType.COMMAND) and self.current().value == r'\\':
                self.advance()

        # Expect \end{cases} if we started with \begin{cases}
        if self.match_command(r'\end'):
            self.advance()
            self.expect(TokenType.LBRACE)
            if self.current().value == 'cases':
                self.advance()
            self.expect(TokenType.RBRACE)

        return CasesNode(cases)

    def parse_array(self) -> ASTNode:
        """Parse an array environment."""
        # Similar to matrix but with column specification
        self.expect(TokenType.LBRACE)
        # Skip column spec for now
        while not self.match(TokenType.RBRACE) and not self.match(TokenType.EOF):
            self.advance()
        self.expect(TokenType.RBRACE)

        # Parse like a matrix
        return self.parse_matrix('array')

    def expect_command(self, *commands: str) -> Token:
        """Expect a specific command."""
        token = self.current()
        if token.type != TokenType.COMMAND or token.value not in commands:
            self.error(f"Expected command {commands}")
        return self.advance()


# =============================================================================
# Rendering Functions
# =============================================================================

# Unicode mappings for symbols
UNICODE_GREEK = {
    'alpha': 'α', 'beta': 'β', 'gamma': 'γ', 'delta': 'δ',
    'epsilon': 'ε', 'varepsilon': 'ε', 'zeta': 'ζ', 'eta': 'η',
    'theta': 'θ', 'vartheta': 'ϑ', 'iota': 'ι', 'kappa': 'κ',
    'lambda': 'λ', 'mu': 'μ', 'nu': 'ν', 'xi': 'ξ',
    'omicron': 'ο', 'pi': 'π', 'varpi': 'ϖ', 'rho': 'ρ',
    'varrho': 'ϱ', 'sigma': 'σ', 'varsigma': 'ς', 'tau': 'τ',
    'upsilon': 'υ', 'phi': 'φ', 'varphi': 'φ', 'chi': 'χ',
    'psi': 'ψ', 'omega': 'ω',
    # Uppercase
    'Gamma': 'Γ', 'Delta': 'Δ', 'Theta': 'Θ', 'Lambda': 'Λ',
    'Xi': 'Ξ', 'Pi': 'Π', 'Sigma': 'Σ', 'Upsilon': 'Υ',
    'Phi': 'Φ', 'Psi': 'Ψ', 'Omega': 'Ω',
}

UNICODE_SYMBOLS = {
    'infty': '∞',
    'pm': '±',
    'mp': '∓',
    'times': '×',
    'div': '÷',
    'cdot': '·',
    'ldots': '…',
    'cdots': '⋯',
    'vdots': '⋮',
    'ddots': '⋰',
    'leq': '≤',
    'geq': '≥',
    'neq': '≠',
    'approx': '≈',
    'equiv': '≡',
    'sim': '∼',
    'simeq': '≃',
    'propto': '∝',
    'perp': '⊥',
    'parallel': '∥',
    'leftarrow': '←',
    'Leftarrow': '⇐',
    'rightarrow': '→',
    'Rightarrow': '⇒',
    'leftrightarrow': '↔',
    'Leftrightarrow': '⇔',
    'uparrow': '↑',
    'Uparrow': '⇑',
    'downarrow': '↓',
    'Downarrow': '⇓',
    'in': '∈',
    'notin': '∉',
    'subset': '⊂',
    'subseteq': '⊆',
    'supset': '⊃',
    'supseteq': '⊇',
    'cup': '∪',
    'cap': '∩',
    'setminus': '\\',
    'emptyset': '∅',
    'varnothing': '∅',
    'forall': '∀',
    'exists': '∃',
    'nexists': '∄',
    'neg': '¬',
    'wedge': '∧',
    'vee': '∨',
    'partial': '∂',
    'nabla': '∇',
    'hbar': 'ℏ',
    'ell': 'ℓ',
    'wp': '℘',
    'Im': 'ℑ',
    'Re': 'ℜ',
    'prime': '′',
    'angle': '∠',
    'triangle': '△',
    'dots': '…',
}

# Superscript digits
SUPERSCRIPT = {
    '0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴',
    '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹',
    '+': '⁺', '-': '⁻', '=': '⁼', '(': '⁽', ')': '⁾',
    'a': 'ᵃ', 'b': 'ᵇ', 'c': 'ᶜ', 'd': 'ᵈ', 'e': 'ᵉ',
    'f': 'ᶠ', 'g': 'ᵍ', 'h': 'ʰ', 'i': 'ⁱ', 'j': 'ʲ',
    'k': 'ᵏ', 'l': 'ˡ', 'm': 'ᵐ', 'n': 'ⁿ', 'o': 'ᵒ',
    'p': 'ᵖ', 'r': 'ʳ', 's': 'ˢ', 't': 'ᵗ', 'u': 'ᵘ',
    'v': 'ᵛ', 'w': 'ʷ', 'x': 'ˣ', 'y': 'ʸ', 'z': 'ᶻ',
}

# Subscript digits
SUBSCRIPT = {
    '0': '₀', '1': '₁', '2': '₂', '3': '₃', '4': '₄',
    '5': '₅', '6': '₆', '7': '₇', '8': '₈', '9': '₉',
    '+': '₊', '-': '₋', '=': '₌', '(': '₍', ')': '₎',
    'a': 'ₐ', 'e': 'ₑ', 'h': 'ₕ', 'i': 'ᵢ', 'j': 'ⱼ',
    'k': 'ₖ', 'l': 'ₗ', 'm': 'ₘ', 'n': 'ₙ', 'o': 'ₒ',
    'p': 'ₚ', 'r': 'ᵣ', 's': 'ₛ', 't': 'ₜ', 'u': 'ᵤ',
    'v': 'ᵥ', 'x': 'ₓ', 'y': 'ᵧ', 'z': '₂',
}


def to_superscript(s: str) -> str:
    """Convert string to superscript."""
    return ''.join(SUPERSCRIPT.get(c, c) for c in s)


def to_subscript(s: str) -> str:
    """Convert string to subscript."""
    return ''.join(SUBSCRIPT.get(c, c) for c in s)


class UnicodeRenderer:
    """Renders LaTeX AST to Unicode text."""

    def render(self, node: ASTNode) -> str:
        """Render an AST node to Unicode."""
        method = getattr(self, f'render_{node.__class__.__name__}', None)
        if method:
            return method(node)
        return str(node)

    def render_NumberNode(self, node: NumberNode) -> str:
        return node.value

    def render_IdentifierNode(self, node: IdentifierNode) -> str:
        return node.name

    def render_TextNode(self, node: TextNode) -> str:
        return node.content

    def render_BinaryOpNode(self, node: BinaryOpNode) -> str:
        left = self.render(node.left)
        right = self.render(node.right)

        # Handle special operators
        op_map = {
            '+': ' + ',
            '-': ' - ',
            '*': '·',
            '/': ' / ',
            '=': ' = ',
            'leq': ' ≤ ',
            'geq': ' ≥ ',
            'neq': ' ≠ ',
            'approx': ' ≈ ',
            'equiv': ' ≡ ',
            'sim': ' ∼ ',
            'simeq': ' ≃ ',
            'propto': ' ∝ ',
            'subset': ' ⊂ ',
            'subseteq': ' ⊆ ',
            'supset': ' ⊃ ',
            'supseteq': ' ⊇ ',
            'in': ' ∈ ',
            'notin': ' ∉ ',
        }

        op_str = op_map.get(node.op, f' {node.op} ')

        # Add parentheses if needed for clarity
        if isinstance(node.left, BinaryOpNode) and node.left.op in ('+', '-'):
            left = f'({left})'
        if isinstance(node.right, BinaryOpNode) and node.right.op in ('+', '-'):
            right = f'({right})'

        return left + op_str + right

    def render_UnaryOpNode(self, node: UnaryOpNode) -> str:
        operand = self.render(node.operand)

        if node.op == '-':
            return f'-{operand}'
        elif node.op == 'neg':
            return f'¬{operand}'
        elif node.op == 'mathbf':
            return operand  # Bold not easily represented in plain Unicode
        elif node.op == 'mathbb':
            return operand  # Blackboard bold
        elif node.op == 'mathcal':
            return operand  # Script
        elif node.op == 'mathfrak':
            return operand  # Fraktur

        return operand

    def render_FractionNode(self, node: FractionNode) -> str:
        num = self.render(node.numerator)
        den = self.render(node.denominator)

        # Simple inline fraction
        return f"({num})/({den})"

    def render_SuperscriptNode(self, node: SuperscriptNode) -> str:
        base = self.render(node.base)
        exp = self.render(node.exponent)

        # Convert simple exponents to Unicode
        if isinstance(node.exponent, NumberNode) or isinstance(node.exponent, IdentifierNode):
            exp_unicode = to_superscript(exp)
            if exp_unicode != exp:
                return base + exp_unicode

        return f"{base}^{{{exp}}}"

    def render_SubscriptNode(self, node: SubscriptNode) -> str:
        base = self.render(node.base)
        idx = self.render(node.index)

        # Convert simple subscripts to Unicode
        if isinstance(node.index, NumberNode) or isinstance(node.index, IdentifierNode):
            idx_unicode = to_subscript(idx)
            if idx_unicode != idx:
                return base + idx_unicode

        return f"{base}_{{{idx}}}"

    def render_SubSupNode(self, node: SubSupNode) -> str:
        base = self.render(node.base)

        if node.subscript:
            sub = self.render(node.subscript)
            if isinstance(node.subscript, (NumberNode, IdentifierNode)):
                sub_unicode = to_subscript(sub)
                if sub_unicode != sub:
                    base += sub_unicode
                else:
                    base += f"_{{{sub}}}"
            else:
                base += f"_{{{sub}}}"

        if node.superscript:
            sup = self.render(node.superscript)
            if isinstance(node.superscript, (NumberNode, IdentifierNode)):
                sup_unicode = to_superscript(sup)
                if sup_unicode != sup:
                    base += sup_unicode
                else:
                    base += f"^{{{sup}}}"
            else:
                base += f"^{{{sup}}}"

        return base

    def render_RootNode(self, node: RootNode) -> str:
        radicand = self.render(node.radicand)

        if node.index:
            index = self.render(node.index)
            return f"{index}√({radicand})"

        return f"√({radicand})"

    def render_DelimitedNode(self, node: DelimitedNode) -> str:
        content = self.render(node.content)

        left_map = {'(': '(', '[': '[', '{': '{', '|': '|', '||': '‖', '.': ''}
        right_map = {')': ')', ']': ']', '}': '}', '|': '|', '||': '‖', '.': ''}

        left = left_map.get(node.left_delim, node.left_delim)
        right = right_map.get(node.right_delim, node.right_delim)

        return left + content + right

    def render_FunctionNode(self, node: FunctionNode) -> str:
        if node.argument:
            arg = self.render(node.argument)
            return f"{node.name}({arg})"
        return node.name

    def render_GreekLetterNode(self, node: GreekLetterNode) -> str:
        return UNICODE_GREEK.get(node.letter, node.letter)

    def render_SymbolNode(self, node: SymbolNode) -> str:
        return UNICODE_SYMBOLS.get(node.symbol, node.symbol)

    def render_AccentNode(self, node: AccentNode) -> str:
        base = self.render(node.base)

        accent_map = {
            'hat': lambda x: x + '̂',
            'tilde': lambda x: x + '̃',
            'bar': lambda x: x + '̄',
            'vec': lambda x: x + '⃗',
            'dot': lambda x: x + '̇',
            'ddot': lambda x: x + '̈',
        }

        if node.accent in accent_map:
            return accent_map[node.accent](base)

        return base

    def render_MatrixNode(self, node: MatrixNode) -> str:
        if not node.rows:
            return "[]"

        # Render each cell
        rendered_rows = []
        for row in node.rows:
            rendered_row = [self.render(cell) for cell in row]
            rendered_rows.append(' '.join(rendered_row))

        # Determine matrix brackets
        left = '[' if 'b' in node.matrix_type else '('
        right = ']' if 'b' in node.matrix_type else ')'

        if 'B' in node.matrix_type:
            left = '{'
            right = '}'
        elif 'v' in node.matrix_type:
            left = '|'
            right = '|'
        elif 'V' in node.matrix_type:
            left = '‖'
            right = '‖'

        return left + '; '.join(rendered_rows) + right

    def render_CasesNode(self, node: CasesNode) -> str:
        lines = []
        for value, condition in node.cases:
            val = self.render(value)
            if condition:
                cond = self.render(condition)
                lines.append(f"{val}  if {cond}")
            else:
                lines.append(val)
        return '\\n'.join(lines)

    def render_SumNode(self, node: SumNode) -> str:
        body = self.render(node.body)

        parts = ['∑']
        if node.lower:
            parts.append(to_subscript(self.render(node.lower)))
        if node.upper:
            parts.append(to_superscript(self.render(node.upper)))
        parts.append(body)

        return ''.join(parts)

    def render_ProdNode(self, node: ProdNode) -> str:
        body = self.render(node.body)

        parts = ['∏']
        if node.lower:
            parts.append(to_subscript(self.render(node.lower)))
        if node.upper:
            parts.append(to_superscript(self.render(node.upper)))
        parts.append(body)

        return ''.join(parts)

    def render_IntegralNode(self, node: IntegralNode) -> str:
        body = self.render(node.body)

        symbol = '∮' if node.is_oint else '∫'

        parts = [symbol]
        if node.lower:
            parts.append(to_subscript(self.render(node.lower)))
        if node.upper:
            parts.append(to_superscript(self.render(node.upper)))
        parts.append(body)

        return ''.join(parts)

    def render_LimitNode(self, node: LimitNode) -> str:
        body = self.render(node.body)
        var = self.render(node.variable)
        app = self.render(node.approaches)

        return f"lim_{{{var}→{app}}} {body}"

    def render_BinomialNode(self, node: BinomialNode) -> str:
        n = self.render(node.n)
        k = self.render(node.k)
        return f"C({n},{k})"

    def render_SequenceNode(self, node: SequenceNode) -> str:
        return ' '.join(self.render(expr) for expr in node.expressions)


class HTMLRenderer:
    """Renders LaTeX AST to HTML with MathJax-like formatting."""

    def render(self, node: ASTNode) -> str:
        """Render an AST node to HTML."""
        method = getattr(self, f'render_{node.__class__.__name__}', None)
        if method:
            return method(node)
        return str(node)

    def render_NumberNode(self, node: NumberNode) -> str:
        return f'<span class="number">{node.value}</span>'

    def render_IdentifierNode(self, node: IdentifierNode) -> str:
        return f'<span class="identifier">{node.name}</span>'

    def render_TextNode(self, node: TextNode) -> str:
        return f'<span class="text">{node.content}</span>'

    def render_BinaryOpNode(self, node: BinaryOpNode) -> str:
        left = self.render(node.left)
        right = self.render(node.right)

        op_symbols = {
            '+': '+', '-': '-', '*': '·', '/': '/',
            '=': '=', 'leq': '≤', 'geq': '≥', 'neq': '≠',
            'approx': '≈', 'equiv': '≡', 'sim': '∼',
        }
        op = op_symbols.get(node.op, node.op)

        return f'<span class="binary-op">{left} <span class="operator">{op}</span> {right}</span>'

    def render_UnaryOpNode(self, node: UnaryOpNode) -> str:
        operand = self.render(node.operand)

        if node.op == '-':
            return f'<span class="unary-op">-{operand}</span>'
        elif node.op in ('mathbf', 'mathbb', 'mathcal', 'mathfrak'):
            return f'<span class="{node.op}">{operand}</span>'

        return operand

    def render_FractionNode(self, node: FractionNode) -> str:
        num = self.render(node.numerator)
        den = self.render(node.denominator)
        return f'<span class="fraction"><span class="numerator">{num}</span><span class="denominator">{den}</span></span>'

    def render_SuperscriptNode(self, node: SuperscriptNode) -> str:
        base = self.render(node.base)
        exp = self.render(node.exponent)
        return f'<span class="superscript">{base}<sup>{exp}</sup></span>'

    def render_SubscriptNode(self, node: SubscriptNode) -> str:
        base = self.render(node.base)
        idx = self.render(node.index)
        return f'<span class="subscript">{base}<sub>{idx}</sub></span>'

    def render_SubSupNode(self, node: SubSupNode) -> str:
        base = self.render(node.base)
        result = f'<span class="subsup">{base}'

        if node.subscript:
            idx = self.render(node.subscript)
            result += f'<sub>{idx}</sub>'
        if node.superscript:
            exp = self.render(node.superscript)
            result += f'<sup>{exp}</sup>'

        return result + '</span>'

    def render_RootNode(self, node: RootNode) -> str:
        radicand = self.render(node.radicand)

        if node.index:
            index = self.render(node.index)
            return f'<span class="root"><span class="root-index">{index}</span><span class="radicand">{radicand}</span></span>'

        return f'<span class="sqrt"><span class="radicand">{radicand}</span></span>'

    def render_DelimitedNode(self, node: DelimitedNode) -> str:
        content = self.render(node.content)
        return f'<span class="delimited"><span class="delim-left">{node.left_delim}</span>{content}<span class="delim-right">{node.right_delim}</span></span>'

    def render_FunctionNode(self, node: FunctionNode) -> str:
        if node.argument:
            arg = self.render(node.argument)
            return f'<span class="function">{node.name}</span>({arg})'
        return f'<span class="function">{node.name}</span>'

    def render_GreekLetterNode(self, node: GreekLetterNode) -> str:
        letter = UNICODE_GREEK.get(node.letter, node.letter)
        return f'<span class="greek">{letter}</span>'

    def render_SymbolNode(self, node: SymbolNode) -> str:
        symbol = UNICODE_SYMBOLS.get(node.symbol, node.symbol)
        return f'<span class="symbol">{symbol}</span>'

    def render_AccentNode(self, node: AccentNode) -> str:
        base = self.render(node.base)
        return f'<span class="accent-{node.accent}">{base}</span>'

    def render_MatrixNode(self, node: MatrixNode) -> str:
        if not node.rows:
            return '<table class="matrix"></table>'

        html = ['<table class="matrix">']
        for row in node.rows:
            html.append('<tr>')
            for cell in row:
                html.append(f'<td>{self.render(cell)}</td>')
            html.append('</tr>')
        html.append('</table>')

        return ''.join(html)

    def render_CasesNode(self, node: CasesNode) -> str:
        html = ['<table class="cases">']
        for value, condition in node.cases:
            val = self.render(value)
            if condition:
                cond = self.render(condition)
                html.append(f'<tr><td>{val}</td><td class="cases-sep">if</td><td>{cond}</td></tr>')
            else:
                html.append(f'<tr><td colspan="3">{val}</td></tr>')
        html.append('</table>')
        return ''.join(html)

    def render_SumNode(self, node: SumNode) -> str:
        body = self.render(node.body)
        result = '<span class="sum">∑'

        if node.lower:
            result += f'<sub class="sum-lower">{self.render(node.lower)}</sub>'
        if node.upper:
            result += f'<sup class="sum-upper">{self.render(node.upper)}</sup>'

        result += f'<span class="sum-body">{body}</span></span>'
        return result

    def render_ProdNode(self, node: ProdNode) -> str:
        body = self.render(node.body)
        result = '<span class="prod">∏'

        if node.lower:
            result += f'<sub class="prod-lower">{self.render(node.lower)}</sub>'
        if node.upper:
            result += f'<sup class="prod-upper">{self.render(node.upper)}</sup>'

        result += f'<span class="prod-body">{body}</span></span>'
        return result

    def render_IntegralNode(self, node: IntegralNode) -> str:
        body = self.render(node.body)
        symbol = '∮' if node.is_oint else '∫'

        result = f'<span class="integral">{symbol}'

        if node.lower:
            result += f'<sub class="int-lower">{self.render(node.lower)}</sub>'
        if node.upper:
            result += f'<sup class="int-upper">{self.render(node.upper)}</sup>'

        result += f'<span class="int-body">{body}</span></span>'
        return result

    def render_LimitNode(self, node: LimitNode) -> str:
        body = self.render(node.body)
        var = self.render(node.variable)
        app = self.render(node.approaches)

        return f'<span class="limit">lim<sub>{var}→{app}</sub>{body}</span>'

    def render_BinomialNode(self, node: BinomialNode) -> str:
        n = self.render(node.n)
        k = self.render(node.k)
        return f'<span class="binomial">(<span class="binom-top">{n}</span><span class="binom-bottom">{k}</span>)</span>'

    def render_SequenceNode(self, node: SequenceNode) -> str:
        rendered = [self.render(expr) for expr in node.expressions]
        return ' '.join(rendered)


# =============================================================================
# Public API
# =============================================================================

def parse(text: str) -> ASTNode:
    """
    Parse a LaTeX math expression and return the AST.

    Args:
        text: The LaTeX math expression to parse

    Returns:
        The AST root node

    Raises:
        LexerError: If lexical analysis fails
        ParseError: If parsing fails
    """
    lexer = LatexMathLexer(text)
    tokens = lexer.tokenize()
    parser = LatexMathParser(tokens)
    return parser.parse()


def tokenize(text: str) -> List[Token]:
    """
    Tokenize a LaTeX math expression.

    Args:
        text: The LaTeX math expression to tokenize

    Returns:
        List of tokens
    """
    lexer = LatexMathLexer(text)
    return lexer.tokenize()


def render_unicode(node: ASTNode) -> str:
    """
    Render an AST to Unicode text.

    Args:
        node: The AST node to render

    Returns:
        Unicode representation of the math expression
    """
    renderer = UnicodeRenderer()
    return renderer.render(node)


def render_html(node: ASTNode) -> str:
    """
    Render an AST to HTML.

    Args:
        node: The AST node to render

    Returns:
        HTML representation of the math expression
    """
    renderer = HTMLRenderer()
    return renderer.render(node)


# For convenience, module-level render functions
latex_to_unicode = render_unicode
latex_to_html = render_html


def parse_and_render(text: str, format: str = 'unicode') -> str:
    """
    Parse and render a LaTeX math expression in one step.

    Args:
        text: The LaTeX math expression
        format: Output format ('unicode' or 'html')

    Returns:
        Rendered representation
    """
    ast = parse(text)
    if format.lower() == 'unicode':
        return render_unicode(ast)
    elif format.lower() == 'html':
        return render_html(ast)
    else:
        raise ValueError(f"Unknown format: {format}")


# =============================================================================
# Example Usage and Tests
# =============================================================================

if __name__ == "__main__":
    # Example expressions
    examples = [
        r"x^2 + y^2 = z^2",
        r"\frac{1}{2} + \frac{3}{4}",
        r"\sqrt{x^2 + y^2}",
        r"\sqrt[3]{27}",
        r"\sum_{i=1}^{n} i^2",
        r"\int_{0}^{\infty} e^{-x} dx",
        r"\alpha + \beta = \gamma",
        r"\sin^2(x) + \cos^2(x) = 1",
        r"\lim_{x \to 0} \frac{\sin(x)}{x}",
        r"\binom{n}{k} = \frac{n!}{k!(n-k)!}",
        r"A_{ij} = B_{ji}",
        r"x_{i}^{j}",
        r"\mathbf{x} \cdot \mathbf{y}",
        r"\hat{x} + \bar{y}",
    ]

    print("LaTeX Math Parser Examples")
    print("=" * 50)

    for latex in examples:
        try:
            ast = parse(latex)
            unicode_result = render_unicode(ast)
            print(f"LaTeX: {latex}")
            print(f"Unicode: {unicode_result}")
            print()
        except Exception as e:
            print(f"LaTeX: {latex}")
            print(f"Error: {e}")
            print()
