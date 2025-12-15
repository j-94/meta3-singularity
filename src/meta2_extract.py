import ast, pathlib, importlib.util, networkx as nx, json

repo = pathlib.Path('.')
semantics = {'nodes': [], 'links': [], 'matrix': {}}

# --- Scan L1/L2/L3 source modules ---
for lvl in ('L1','L2','L3'):
    for pyf in (repo/lvl.lower()).rglob('*.py'):
        code = pyf.read_text()
        tree = ast.parse(code)
        G = nx.DiGraph(name=f'{lvl}:{pyf.stem}')
        for node in ast.walk(tree):
            if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
                G.add_node(node.name, level=lvl, lineno=node.lineno)
                for base in getattr(node, 'bases', []):
                    if hasattr(base, 'id'):
                        G.add_edge(node.name, base.id)
        semantics['nodes'].extend([{'id':n,'level':G.graph['name']} for n in G.nodes])
        semantics['links'].extend([{'s':u,'t':v,'level':G.graph['name']} for u,v in G.edges])

# --- Extract bit-native tuning metrics ---
semantics['matrix'] = {n['id']: bin(hash(n['id'])) for n in semantics['nodes']}

json.dump(semantics, open('system_matrix.json','w'), indent=2)