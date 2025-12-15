#!/usr/bin/env python3
# META — Semantic Matter Extractor (v2.1)
import os, json, subprocess, ast, pathlib
def walk_files():
    p = pathlib.Path('.')
    return [str(f) for f in p.rglob('*') if f.is_file() and not str(f).startswith('.git')]
def extract_ast(path):
    with open(path, 'r', encoding='utf-8', errors='ignore') as fh:
        try:
            tree = ast.parse(fh.read())
            return [n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]
        except SyntaxError:
            return []
def git_log(path):
    raw = subprocess.check_output(['git', 'log', '--pretty=format:%H|%ai', '--', path])
    return [l.split('|') for l in raw.decode().splitlines()] if raw else []
graph = {}
for f in walk_files():
    nodes = extract_ast(f)
    timeline = git_log(f)
    graph[f] = {
        'functions': nodes,
        'timeline': timeline[:3],
        'lines': len(open(f).readlines()) if f.endswith('.py') else 0
    }
# Output semantic atoms to cache
pathlib.Path('meta_archive_semantic.json').write_text(json.dumps(graph, indent=2))
print('[META] Semantic Matrix updated → ./meta_archive_semantic.json')