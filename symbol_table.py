# symbol_table.py
import re

class Symbol:
    def __init__(self, name, sym_type, scope, line):
        self.name = name
        self.type = sym_type
        self.scope = scope
        self.line = line

    def __repr__(self):
        return f"{self.name}\t{self.type}\t{self.scope}\tLine {self.line}"

class SymbolTable:
    def __init__(self):
        self.symbols = []

    def add(self, name, sym_type, scope, line):
        if not self.lookup(name, scope):
            self.symbols.append(Symbol(name, sym_type, scope, line))

    def lookup(self, name, scope):
        return any(sym.name == name and sym.scope == scope for sym in self.symbols)

    def __str__(self):
        output = "Name\tType\tScope\tLocation\n"
        output += "-" * 40 + "\n"
        for sym in self.symbols:
            output += str(sym) + "\n"
        return output

# Basic regex-based scanner to simulate symbol table creation
# In production, symbols should be built from parser's AST

def generate(code):
    table = SymbolTable()
    lines = code.splitlines()
    current_scope = 'global'
    line_no = 0

    for line in lines:
        line_no += 1
        # Match function definitions
        match_fn = re.match(r'(int|float|void|char|double)\s+(\w+)\s*\((.*?)\)', line)
        if match_fn:
            rtype, name, params = match_fn.groups()
            table.add(name, f"Function ({rtype})", current_scope, line_no)
            current_scope = name
            if params.strip():
                for param in params.split(','):
                    param = param.strip()
                    if param:
                        ptype, pname = param.split()[:2]
                        table.add(pname, ptype, current_scope, line_no)
            continue

        # Match variable declarations
        match_decl = re.findall(r'\b(int|float|char|double)\s+([^;]+);', line)
        for dtype, vars_str in match_decl:
            vars_list = vars_str.split(',')
            for var in vars_list:
                var = var.strip().split('=')[0].strip()
                if var:
                    table.add(var, dtype, current_scope, line_no)

        # Reset scope after function ends (simplified assumption)
        if '}' in line:
            current_scope = 'global'

    return str(table)