#!/usr/bin/env python3
"""
Semantic extractor & Matrix re-writer for sensemaking-ruliad
Uses AST + import analysis to map all causal channels (files, symbols, UI).
"""
import ast, json, os, pkgutil
from pathlib import Path

ROOT = Path('./sensemaking-ruliad')
MATRIX = {}

class GraphBuilder(ast.NodeVisitor):
    def __init__(self, file_path):
        self.file = file_path
        self.links = set()
    def visit_Import(self, node):
        for alias in node.names:
            self.links.add((self.file, alias.name))
    def visit_ImportFrom(self, node):
        base = node.module or ''
        for alias in node.names:
            self.links.add((self.file, f'{base}.{alias.name}'))

for py in ROOT.rglob('*.py'):
    code = py.read_text()
    try:
        tree = ast.parse(code, filename=str(py))
    except SyntaxError:
        continue
    visitor = GraphBuilder(str(py))
    visitor.visit(tree)
    MATRIX[str(py)] = list(visitor.links)

# Flatten UI cross-references (luckily *.py & *.js contain imports)
ui_links = []
for ui_file in (ROOT / 'ui').rglob('*.js'):
    txt = ui_file.read_text()
    for ln in txt.splitlines():
        if 'import ' in ln and ' from ' in ln:
            target = ln.split(' from ')[1].strip("'\"").lstrip('.').lstrip('/')
            ui_links.append((str(ui_file), target))
MATRIX['ui'] = ui_links

(Path('docs/matrix.json')).write_text(json.dumps(MATRIX, indent=2))
print('System Matrix exported → docs/matrix.json')