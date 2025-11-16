# utils/ast.py
from graphviz import Digraph

class ASTNode:
    def __init__(self, kind, children=None, value=None):
        self.kind = kind
        self.children = children or []
        self.value = value

    def label(self):
        return f"{self.kind}: {self.value}" if self.value is not None else self.kind

def make_node(kind, children=None, value=None):
    return ASTNode(kind, children, value)

def make_leaf(kind, value):
    return ASTNode(kind, value=value)

def build_graphviz_tree(node, graph=None, parent_id=None, node_id=0):
    if graph is None:
        graph = Digraph()
    current_id = str(node_id)
    label = node.label()
    graph.node(current_id, label)

    if parent_id is not None:
        graph.edge(parent_id, current_id)

    next_id = node_id + 1
    for child in node.children:
        if isinstance(child, ASTNode):
            graph, next_id = build_graphviz_tree(child, graph, current_id, next_id)
        else:
            child_id = str(next_id)
            graph.node(child_id, str(child))
            graph.edge(current_id, child_id)
            next_id += 1

    return graph, next_id

def generate_ast(code):
    import parser
    tree, errors = parser.parse(code)
    if errors:
        return "AST generation failed due to syntax errors."

    graph, _ = build_graphviz_tree(tree)
    graph.render('ast_output', format='png', cleanup=True)
    return "AST tree image generated as 'ast_output.png'"
