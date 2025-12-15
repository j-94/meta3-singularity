import os, ast, json

class Semantics:
    def __init__(self, root='.'):
        self.nodes = {}
        self.edges = []
        self.root = root

    def scan(self):
        for base, _, files in os.walk(self.root):
            for f in files:
                if f.endswith('.py'):
                    self._digest(os.path.join(base, f))

    def _digest(self, path):
        with open(path) as fp:
            try:
                tree = ast.parse(fp.read())
            except SyntaxError:
                return
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                klass = node.name
                self.nodes.setdefault(klass, {"path": path, "methods": [], "uses": []})
                for n in ast.walk(node):
                    if isinstance(n, ast.FunctionDef):
                        self.nodes[klass]["methods"].append(n.name)
            elif isinstance(node, ast.Call):
                name = ast.unparse(node.func) if hasattr(ast, 'unparse') else "<expr>"
                self.edges.append((path, name))

    def compress(self):
        bundle = {"nodes": self.nodes, "edges": self.edges}
        with open('system-matrix.json', 'w') as fp:
            json.dump(bundle, fp, indent=2)

if __name__ == "__main__":
    s = Semantics()
    s.scan()
    s.compress()