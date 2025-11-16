# lexer.py
import ply.lex as lex

# Reserved keywords
reserved = {
    'int': 'INT',
    'float': 'FLOAT_TYPE',
    'char': 'CHAR',
    'void': 'VOID',
    'if': 'IF',
    'else': 'ELSE',
    'while': 'WHILE',
    'for': 'FOR',
    'return': 'RETURN',
    'break': 'BREAK',
    'continue': 'CONTINUE'
}

# Token list
tokens = list(reserved.values()) + [
    'ID', 'NUMBER', 'FLOAT', 'STRING', 'CHARACTER',
    'PLUS', 'MINUS', 'MULT', 'DIV', 'MOD',
    'ASSIGN',
    'EQ', 'NEQ', 'LT', 'GT', 'LTE', 'GTE',
    'AND', 'OR', 'NOT',
    'LPAREN', 'RPAREN', 'LBRACE', 'RBRACE',
    'SEMI', 'COMMA'
]

# Operators and symbols
t_PLUS    = r'\+'
t_MINUS   = r'-'
t_MULT    = r'\*'
t_DIV     = r'/'
t_MOD     = r'%'
t_ASSIGN  = r'='
t_EQ      = r'=='
t_NEQ     = r'!='
t_LT      = r'<'
t_GT      = r'>'
t_LTE     = r'<='
t_GTE     = r'>='
t_AND     = r'&&'
t_OR      = r'\|\|'
t_NOT     = r'!'
t_LPAREN  = r'\('
t_RPAREN  = r'\)'
t_LBRACE  = r'\{'
t_RBRACE  = r'\}'
t_SEMI    = r';'
t_COMMA   = r','

# Character constant
def t_CHARACTER(t):
    r'\'([^\\\n])\''
    t.value = t.value[1:-1]
    return t

# String literal
def t_STRING(t):
    r'\"([^\\\n]|(\\.))*?\"'
    t.value = t.value[1:-1]
    return t

def t_FLOAT(t):
    r'\d+\.\d+'
    t.value = float(t.value)
    return t

def t_NUMBER(t):
    r'\d+'
    t.value = int(t.value)
    return t

def t_ID(t):
    r'[a-zA-Z_][a-zA-Z_0-9]*'
    t.type = reserved.get(t.value, 'ID')
    return t

def t_COMMENT(t):
    r'\/\/.*|/\*(.|\n)*?\*/'
    pass

def t_newline(t):
    r'\n+'
    t.lexer.lineno += len(t.value)

t_ignore = ' \t\r'

def t_error(t):
    print(f"Illegal character '{t.value[0]}' at line {t.lineno}")
    t.lexer.skip(1)

# Tokenize function for GUI
def tokenize(code):
    lexer = lex.lex(module=__import__('lexer'))
    lexer.lineno = 1
    lexer.input(code)
    result = []
    while True:
        tok = lexer.token()
        if not tok:
            break
        result.append(f"{tok.type}('{tok.value}') at line {tok.lineno}")
    return result
