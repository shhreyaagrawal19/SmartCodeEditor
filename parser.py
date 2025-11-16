# parser.py
import ply.yacc as yacc
import ply.lex as lex
import lexer  # ✅ import full lexer module
import utils.ast as ast
import error_handler

# Use token list from lexer module
tokens = lexer.tokens

# Global AST root and error list
ast_root = None
errors = []

# Operator precedence
precedence = (
    ('left', 'OR'),
    ('left', 'AND'),
    ('left', 'EQ', 'NEQ'),
    ('left', 'LT', 'LTE', 'GT', 'GTE'),
    ('left', 'PLUS', 'MINUS'),
    ('left', 'MULT', 'DIV', 'MOD'),
    ('right', 'NOT'),
)

# -------------------------------
# Grammar Rules
# -------------------------------

def p_program(p):
    '''program : external_declaration program
               | external_declaration'''
    if len(p) == 3:
        p[0] = ast.make_node('Program', [p[1], p[2]])
    else:
        p[0] = ast.make_node('Program', [p[1]])
    global ast_root
    ast_root = p[0]

def p_external_declaration(p):
    '''external_declaration : function_definition
                            | declaration'''
    p[0] = p[1]

def p_function_definition(p):
    '''function_definition : type_specifier ID LPAREN parameter_list RPAREN compound_stmt'''
    p[0] = ast.make_node('Function', [p[1], ast.make_leaf('ID', p[2]), p[4], p[6]])

def p_parameter_list(p):
    '''parameter_list : parameter COMMA parameter_list
                      | parameter
                      | empty'''
    if len(p) == 4:
        p[0] = ast.make_node('Params', [p[1]] + p[3].children)
    elif p[1] != 'empty':
        p[0] = ast.make_node('Params', [p[1]])
    else:
        p[0] = ast.make_node('Params', [])

def p_parameter(p):
    'parameter : type_specifier ID'
    p[0] = ast.make_node('Param', [p[1], ast.make_leaf('ID', p[2])])

def p_type_specifier(p):
    '''type_specifier : INT
                      | FLOAT_TYPE
                      | CHAR
                      | VOID'''
    p[0] = ast.make_leaf('Type', p[1])

def p_declaration(p):
    'declaration : type_specifier init_declarator_list SEMI'
    p[0] = ast.make_node('Declaration', [p[1], p[2]])

def p_init_declarator_list(p):
    '''init_declarator_list : init_declarator
                            | init_declarator COMMA init_declarator_list'''
    if len(p) == 2:
        p[0] = ast.make_node('InitList', [p[1]])
    else:
        p[0] = ast.make_node('InitList', [p[1]] + p[3].children)

def p_init_declarator(p):
    '''init_declarator : ID
                       | ID ASSIGN expression'''
    if len(p) == 2:
        p[0] = ast.make_node('Var', [ast.make_leaf('ID', p[1])])
    else:
        p[0] = ast.make_node('Assign', [ast.make_leaf('ID', p[1]), p[3]])

def p_expression_binop(p):
    '''expression : expression PLUS expression
                  | expression MINUS expression
                  | expression MULT expression
                  | expression DIV expression
                  | expression MOD expression
                  | expression EQ expression
                  | expression NEQ expression
                  | expression GT expression
                  | expression LT expression
                  | expression GTE expression
                  | expression LTE expression
                  | expression AND expression
                  | expression OR expression'''
    p[0] = ast.make_node('BinOp', [p[1], p[3]], p[2])

def p_expression_group(p):
    'expression : LPAREN expression RPAREN'
    p[0] = p[2]

def p_expression_number(p):
    '''expression : NUMBER
                  | FLOAT'''
    p[0] = ast.make_leaf('Num', p[1])

def p_expression_char(p):
    'expression : CHARACTER'
    p[0] = ast.make_leaf('Char', p[1])

def p_expression_string(p):
    'expression : STRING'
    p[0] = ast.make_leaf('String', p[1])

def p_expression_id(p):
    'expression : ID'
    p[0] = ast.make_leaf('ID', p[1])

def p_expression_assign(p):
    'expression : ID ASSIGN expression'
    p[0] = ast.make_node('Assign', [ast.make_leaf('ID', p[1]), p[3]])

def p_expression_func_call(p):
    'expression : ID LPAREN arg_list RPAREN'
    p[0] = ast.make_node('FuncCall', [ast.make_leaf('ID', p[1]), p[3]])

def p_arg_list(p):
    '''arg_list : expression COMMA arg_list
                | expression
                | empty'''
    if len(p) == 4:
        p[0] = ast.make_node('Args', [p[1]] + p[3].children)
    elif p[1] != 'empty':
        p[0] = ast.make_node('Args', [p[1]])
    else:
        p[0] = ast.make_node('Args', [])

def p_compound_stmt(p):
    'compound_stmt : LBRACE statement_list RBRACE'
    p[0] = ast.make_node('Block', p[2])

def p_statement_list(p):
    '''statement_list : statement statement_list
                      | statement
                      | empty'''
    if len(p) == 3:
        p[0] = [p[1]] + p[2]
    elif p[1] != 'empty':
        p[0] = [p[1]]
    else:
        p[0] = []

def p_statement_expr(p):
    'statement : expression SEMI'
    p[0] = ast.make_node('ExprStmt', [p[1]])

def p_statement_decl(p):
    'statement : declaration'
    p[0] = p[1]

def p_statement_return(p):
    'statement : RETURN expression SEMI'
    p[0] = ast.make_node('Return', [p[2]])

def p_empty(p):
    'empty :'
    p[0] = 'empty'

errors = []

def p_error(p):
    if p:
        message = f"Syntax error at '{p.value}' (line {p.lineno})"
        detailed = error_handler.suggest(p)
        errors.append(message + '\n' + detailed)
    else:
        errors.append("Syntax error at EOF (unexpected end of input).")

# Build the parser
parser = yacc.yacc()

# Use this in other modules
def parse(code):
    global errors
    errors = []

    lexer_instance = lex.lex(module=lexer)
    lexer_instance.input(code)
    result = parser.parse(code, lexer=lexer_instance)

    # Defensive check
    if not isinstance(result, ast.ASTNode):
        return None, ["Invalid AST generated"]

    return result, errors

