import re, ast, json, subprocess, os

def git_log():
    cmd = ["git", "log", "--oneline", "--graph", "--all", "--format='%H|%s|%an|%ad'"]
    p = subprocess.check_output(cmd, text=True).strip().splitlines()
    return [ln.split('|') for ln in p]

def file_ast(path):
    try:
        with open(path) as f:
            tree = ast.parse(f.read(), path)
        return [n for n in ast.walk(tree) if isinstance(n, (ast.ClassDef, ast.FunctionDef))]
    except: return []

def repo_map(root='.'):
    g = {}
    for dirpath, _, files in os.walk(root):
        for fn in files:
            if fn.endswith('.py') or fn.endswith('.js') or fn.endswith('.json'):
                fp = os.path.join(dirpath, fn)
                g[fp] = file_ast(fp)
    return g

universe = {
    'commits': git_log(),
    'semantic_graph': repo_map('src'),
    'kernel_signature': 'A·U·P·E·Δ·T·M'
}
with open('system_matrix.json', 'w') as mtx:
    json.dump(universe, mtx, indent=2)
print('System Matrix synchronized.')