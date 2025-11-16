from collections import defaultdict
import hashlib
from graphviz import Digraph
import parser
import utils.ast as ast
import os

class DAGNode:
    def __init__(self, op=None, left=None, right=None, value=None):
        self.op = op
        self.left = left
        self.right = right
        self.value = value
        self.id = self.compute_id()

    def compute_id(self):
        try:
            if self.value is not None:
                return f"VAL({self.value})"
            if self.op and self.left and self.right:
                left_id = str(self.left.id) if self.left else "None"
                right_id = str(self.right.id) if self.right else "None"
                h = hashlib.md5((str(self.op) + left_id + right_id).encode()).hexdigest()
                return f"{self.op}[{h[:5]}]"
            return f"TEMP({id(self)})"
        except Exception as e:
            return f"INVALID_NODE({e})"

    def __str__(self, level=0):
        indent = '  ' * level
        if self.value is not None:
            return f"{indent}{self.id}: {self.value}\n"
        result = f"{indent}{self.id}: {self.op}\n"
        if self.left:
            result += self.left.__str__(level + 1)
        if self.right:
            result += self.right.__str__(level + 1)
        return result

cache = {}

def build_dag(node):
    if node is None:
        return None

    if node.kind == 'Num' or node.kind == 'Char' or node.kind == 'ID':
        key = f"VAL({node.value})"
        if key in cache:
            return cache[key]
        dag = DAGNode(value=node.value)
        cache[key] = dag
        return dag

    elif node.kind == 'BinOp':
        left = build_dag(node.children[0])
        right = build_dag(node.children[1])
        key = f"{node.value}|{left.id}|{right.id}"
        if key in cache:
            return cache[key]
        dag = DAGNode(op=node.value, left=left, right=right)
        cache[key] = dag
        return dag

    elif node.kind == 'Assign':
        return build_dag(node.children[1])  # Only use RHS for DAG purposes

    return None

def visualize_dag(dag_root, filename="dag_output"):
    dot = Digraph(comment="DAG")
    visited = set()

    def add_node(n):
        if n is None or n.id in visited:
            return
        visited.add(n.id)
        label = n.value if n.value is not None else n.op
        dot.node(n.id, label)
        if n.left:
            add_node(n.left)
            dot.edge(n.left.id, n.id)
        if n.right:
            add_node(n.right)
            dot.edge(n.right.id, n.id)

    add_node(dag_root)
    dot.render(filename, format='png', cleanup=True)

def generate_dag(code):
    from graphviz import Digraph
    import parser
    import utils.ast as ast
    global cache
    cache = {}

    # Parse input code
    tree, errors = parser.parse(code)
    if errors or tree is None:
        # Delete old image if any
        if os.path.exists("dag_output.png"):
            os.remove("dag_output.png")
        return "DAG generation failed due to syntax errors."

    dag_roots = []

    def extract_expr_nodes(node):
        if node is None or not isinstance(node, ast.ASTNode):
            return
        if node.kind in ('ExprStmt', 'Assign', 'BinOp', 'Return'):
            try:
                expr = node if node.kind == 'BinOp' else node.children[-1]
                if isinstance(expr, ast.ASTNode):
                    dag_node = build_dag(expr)
                    if dag_node:
                        dag_roots.append(dag_node)
            except Exception as e:
                print("Error during DAG building:", e)
        if hasattr(node, 'children'):
            for child in node.children:
                extract_expr_nodes(child)

    extract_expr_nodes(tree)

    if not dag_roots:
        if os.path.exists("dag_output.png"):
            os.remove("dag_output.png")
        return "No expression nodes found."

    # Generate Graphviz DAG
    dot = Digraph(comment="DAG")
    visited = set()

    def add_node(n):
        if n is None or n.id in visited:
            return
        visited.add(n.id)
        label = str(n.value) if n.value is not None else str(n.op)
        dot.node(n.id, label)
        if n.left:
            add_node(n.left)
            dot.edge(n.left.id, n.id)
        if n.right:
            add_node(n.right)
            dot.edge(n.right.id, n.id)

    for root in dag_roots:
        add_node(root)

    dot.render("dag_output", format='png', cleanup=True)
    return "DAG tree image generated as 'dag_output.png'"
