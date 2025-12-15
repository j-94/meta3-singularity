import ast,os,json,pathlib,subprocess

def extract_semantics(root='scira'):
    entities = {}
    for p in pathlib.Path(root).rglob('*.py'):
        try:
            tree = ast.parse(p.read_text(), filename=str(p))
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                entities[node.name] = {
                    'type': 'class',
                    'file': str(p),
                    'lineno': node.lineno,
                    'bases': [ast.unparse(b) if isinstance(b,ast.Name) else str(b) for b in node.bases]
                }
            elif isinstance(node, ast.FunctionDef):
                entities[node.name] = {
                    'type': 'function',
                    'file': str(p),
                    'lineno': node.lineno,
                    'arg_cnt': len(node.args.args)
                }
    j = json.dumps(entities, indent=2, sort_keys=True)
    pathlib.Path('reports/semantics.json').write_text(j)
    return entities

if __name__ == '__main__':
    data = extract_semantics()
    print('depth:', len(data))