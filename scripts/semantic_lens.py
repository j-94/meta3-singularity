import os, ast, json, pathlib

repo = pathlib.Path('.')
breadth = lambda d=repo: [p for p in d.glob('**/*') if p.suffix in {'.py', '.json', '.toml', '.yml', '.yaml'}]
texts = {str(p.relative_to(repo)): p.read_text() for p in breadth() if p.is_file()}
tokens = []
for f, src in texts.items():
    try:
        tree = ast.parse(src, filename=f)
        for n in ast.walk(tree):
            if isinstance(n, ast.ClassDef):
                tokens.append({'type':'class','name':n.name,'file':f})
            elif isinstance(n, ast.FunctionDef):
                tokens.append({'type':'fn','name':n.name,'file':f})
            elif isinstance(n, ast.Assign) and any(isinstance(t, ast.Name) for t in n.targets):
                tokens.append({'type':'var','name':ast.unparse(n.targets).strip(),'file':f})
    except Exception:
        pass

matrix = [[ '.' if x==y else '*' for x in range(16)] for y in range(16)]
meta = []
for t in tokens:
    seed = sum(ord(c) for c in t['name']) % 256
    x,y = seed//16, seed%16
    matrix[y][x] = t['name'][0]
    meta.append(t)

data = {'tokens': meta, 'matrix': matrix, 'ts': str(__import__('time').time())}
print(json.dumps(data, indent=2))