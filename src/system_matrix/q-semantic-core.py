import ast, re, graphviz, os

SEMANTIC_VECTORS = lambda t: {
  'nodes'   : list({n for n in ast.walk(ast.parse(t)) if isinstance(n, (ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef))}),
  'edges'   : {(a,b) for a in SEMANTIC_VECTORS(t)['nodes'] for b in a.body if isinstance(b, (ast.FunctionDef, ast.ClassDef))},
  'archetype': lambda: f'Φ-{hash(t)&0xffff:04x}'
}

class ΩMetaSuiteEngine:
    """System-Aware Meta-Semantic Transpiler"""
    φ        = lambda self, f: ast.unparse(ast.fix_missing_locations(ast.increment_lineno(ast.parse(open(f).read()), n=1)))
    ∂        = lambda self, g: SEMANTIC_VECTORS(g)
    ∇        = lambda self, h: graphviz.Digraph('Ω').attr('rankdir', 'TB').edges({f"{a.name}:{b.name}" for a,b in SEMANTIC_VECTORS(h)['edges']})
    Θ        = lambda self, dir: self.∇(''.join(open(os.path.join(dir,f)).read() for f in os.listdir(dir) if f.endswith('.py'))).render(f'{dir}/system_matrix', format='png')

# Pipeline:
# λsrc = ΩMetaSuiteEngine(); λsrc.Θ('/workspace/meta-suite-engine/src')  # generates /workspace/../system_matrix.png