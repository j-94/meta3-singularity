import os, ast, json
def extract_ast(path, res):
    try:
        with open(path, encoding='utf-8') as f:
            tree = ast.parse(f.read())
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                res[path] = res.get(path, [])
                res[path].append(node.name)
    except: pass
repo_graph = {}
for root, _, files in os.walk('.'):
    for f in files:
        if f.endswith('.py'):
            extract_ast(os.path.join(root, f), repo_graph)
json.dump(repo_graph, open('matrix/semantics.json', 'w'), indent=2)