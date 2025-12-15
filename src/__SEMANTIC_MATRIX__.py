import ast, os, sys, igraph as ig, hashlib, networkx as nx
from pathlib import Path

# === SEMANTIC SPIDER ===
def crawl_semantics(root='v0-production'):
    g = nx.DiGraph()
    root = Path(root)
    pyfiles = list(root.rglob('*.py'))
    no_node = object()
    
    # === NODE MATERIALIZATION ===
    for f in pyfiles:
        id = f.relative_to(root)
        meta = ast.parse(f.read_text())
        
        semantics = {
            'classes': [c.name for c in ast.walk(meta) if isinstance(c, ast.ClassDef)],
            'imports': [n.names[0].name for i in ast.walk(meta) 
                       if isinstance(i, (ast.Import, ast.ImportFrom)) for n in i.names],
            'entropy': hashlib.sha1(f.read_bytes()).hexdigest(),
            'cycles': detect_cycles(ast.walk(meta)),
            'surface': calculate_surface(f)
        }
        
        g.add_node(str(id), **semantics, color='surface' if len(semantics['imports'])<3 else 'core')
    
    # === EDGE WEAVING ===
    for n in g.nodes:
        for imp in g.nodes[n]['imports']:
            target = next((f for f in pyfiles if imp_to_path(imp, f)), no_node)
            if target is not no_node and target != n:
                g.add_edge(n, str(target.relative_to(root)), weight=1, type='import')
    
    # === VISIBILITY SCAN ===
    visibility = {k: v for k, v in g.degree(weight='weight')}
    hot = [k for k,v in visibility.items() if v > sum(visibility.values())/len(visibility)]
    
    # === STATE COMPRESSION ===
    return {
        'graph': g,
        'hot_zones': hot,
        'entropy_spectrum': list(set(nx.get_node_attributes(g, 'entropy').values())),
        'cycles': list(nx.simple_cycles(g.to_directed())),
        'oracles': list(nx.algorithms.approximation.maxclique(g.as_undirected()))
    }

def imp_to_path(imp, f):
    rel = str(f.relative_to(Path('v0-production')))
    return imp in rel or imp.split('.')[0] in rel

def detect_cycles(tree):
    return sum(1 for _ in ast.walk(tree))

def calculate_surface(f):
    return len(f.read_text().splitlines())

if __name__ == '__main__':
    matrix = crawl_semantics()
    print(f'🌐 Nodes: {len(matrix["graph"])}')
    print(f'⚡ HotZones: {len(matrix["hot_zones»)}')
    print(f'🌀 Cycles: {len(matrix["cycles"])}')
    nx.write_graphml(matrix['graph'], 'system_matrix.graphml')