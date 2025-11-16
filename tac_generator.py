# tac_generator.py
import utils.ast as ast

temp_count = 0
label_count = 0

def new_temp():
    global temp_count
    temp = f"t{temp_count}"
    temp_count += 1
    return temp

def new_label():
    global label_count
    label = f"L{label_count}"
    label_count += 1
    return label

def generate_expr(node, tac):
    if node is None:
        return ""

    if node.kind == 'Num':
        return str(node.value)

    elif node.kind == 'ID':
        return node.value

    elif node.kind == 'Assign':
        left = generate_expr(node.children[0], tac)
        right = generate_expr(node.children[1], tac)
        tac.append(f"{left} = {right}")
        return left

    elif node.kind == 'BinOp':
        left = generate_expr(node.children[0], tac)
        right = generate_expr(node.children[1], tac)
        temp = new_temp()
        tac.append(f"{temp} = {left} {node.value} {right}")
        return temp

    elif node.kind == 'FuncCall':
        args_code = []
        for arg in node.children[1].children:
            result = generate_expr(arg, tac)
            args_code.append(result)
        for i, arg in enumerate(args_code):
            tac.append(f"param {arg}")
        temp = new_temp()
        tac.append(f"{temp} = call {node.children[0].value}, {len(args_code)}")
        return temp

    else:
        for child in node.children:
            generate_expr(child, tac)
        return ""

def generate_node(node, tac):
    if node is None:
        return

    if node.kind == 'ExprStmt':
        generate_expr(node.children[0], tac)

    elif node.kind == 'Block':
        for stmt in node.children:
            generate_node(stmt, tac)

    elif node.kind == 'Declaration':
        generate_node(node.children[1], tac)

    elif node.kind == 'Assign':
        generate_expr(node, tac)

    elif node.kind == 'Return':
        value = generate_expr(node.children[0], tac)
        tac.append(f"return {value}")

    elif node.kind == 'Function':
        func_name_node = node.children[1]
        func_name = func_name_node.value if hasattr(func_name_node, 'value') else str(func_name_node)
        tac.append(f"function {func_name}:")
        generate_node(node.children[3], tac)
        tac.append(f"end function {func_name}\n")

    else:
        for child in node.children:
            generate_node(child, tac)

def generate(code):
    import parser
    ast_tree, errors = parser.parse(code)
    if errors:
        return "TAC generation failed due to syntax errors."

    global temp_count, label_count
    temp_count = 0
    label_count = 0

    tac = []
    generate_node(ast_tree, tac)
    return '\n'.join(tac)
