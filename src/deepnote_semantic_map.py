import ast, networkx as nx, json
from pathlib import Path

def extract_semantics(repo_root='.'):
    G = nx.DiGraph()
    for py in Path(repo_root).rglob('*.py'):
        if py.name.startswith('_'): continue
        try:
            tree = ast.parse(open(py).read())
            for node in ast.walk(tree):
                if isinstance(node, ast.Name) and isinstance(ctx := ast.Store()):
                    G.add_node(node.id, kind='var', module=py.stem)
                elif isinstance(node, ast.FunctionDef):
                    G.add_node(node.name, kind='func', module=py.stem)
                    for dec in node.decorator_list:
                        if isinstance(dec, ast.Name):
                            G.add_edge(node.name, dec.id, rel='decorator')
                elif isinstance(node, ast.ImportFrom):
                    G.add_edge(py.stem, node.module, rel='import')
        except SyntaxError:
            continue
    return G

if __name__ == '__main__':
    G = extract_semantics()
    data = nx.node_link_data(G)
    Path('src/matrix_update.json').write_text(json.dumps(data, indent=2))
    print('Semantic hypergraph captured.')
