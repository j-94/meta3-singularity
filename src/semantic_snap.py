import ast, json, pathlib, os, sys
snap = {}
for p in pathlib.Path('docs-test').rglob('*.py'):
    with p.open() as f:
        tree = ast.parse(f.read())
    snap[str(p.relative_to('docs-test'))] = [n.__class__.__name__ for n in ast.walk(tree)]
json.dump(snap, sys.stdout)
