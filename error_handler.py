# error_handler.py

def analyze_ast_errors(ast_root):
    errors = []
    declared_vars = {}

    def walk(node):
        if node is None:
            return

        # 🟦 Variable declaration (e.g., int a;)
        if node.kind == "Decl":
            var_type = node.value  # int, float, etc.
            var_name = node.children[0].value

            if var_name in declared_vars:
                errors.append(f"❌ Error: Variable '{var_name}' is already declared.")
            else:
                declared_vars[var_name] = var_type

        # 🟨 Used '==' in assignment-like expression
        if node.kind == "BinOp" and node.value == "==":
            errors.append("⚠️ Warning: Used '==' — did you mean '=' for assignment?")

        # 🟥 Assignment checks
        if node.kind == "Assign":
            var_name = node.children[0].value
            expr_node = node.children[1]

            if var_name not in declared_vars:
                errors.append(f"❌ Error: Variable '{var_name}' is assigned before declaration.")
            elif declared_vars[var_name] == "int" and is_float_expr(expr_node):
                errors.append(f"⚠️ Warning: Assigning float to int variable '{var_name}' will truncate value.")

        # 🟥 Usage of undeclared variable
        if node.kind == "Id":
            var_name = node.value
            if var_name not in declared_vars:
                errors.append(f"❌ Error: Variable '{var_name}' used before declaration.")

        # 🟨 Return value mismatch
        if node.kind == "Return":
            expr = node.children[0] if node.children else None
            if expr and is_float_expr(expr):
                errors.append("⚠️ Warning: Returning float from a function likely declared 'int'.")

        # 🔁 Recursively process children
        for child in getattr(node, "children", []):
            walk(child)

    def is_float_expr(expr_node):
        if expr_node is None:
            return False
        if expr_node.kind == "Num" and '.' in str(expr_node.value):
            return True
        if expr_node.kind == "BinOp":
            return any(is_float_expr(child) for child in expr_node.children)
        return False

    walk(ast_root)

    return errors if errors else ["✅ No syntax or semantic issues found."]


# 📂 Optional Clang output parser (for better GUI display)
def categorize_clang_output(output: str) -> str:
    if "error:" in output:
        return "❌ Clang Compilation Errors:\n" + output
    elif "warning:" in output:
        return "⚠️ Clang Warnings:\n" + output
    elif "runtime error" in output.lower():
        return "🔥 Clang Runtime Issue:\n" + output
    elif "note:" in output:
        return "📌 Notes:\n" + output
    else:
        return "✅ No syntax, semantic, or runtime issues detected.\n" + output
