#!/usr/bin/env python3
import re, os, json, pathlib
root = pathlib.Path('DONKEY-core')

nodes = set()
edges = []
for p in root.glob('**/*'):
    if p.suffix in {'.go', '.py', '.c', '.cpp'}:
        txt = p.read_text(errors='ignore')
        sc = re.findall(r'\b(def\(|func |struct |class |def )(\w+)', txt)
        im = re.findall(r'import\s+["\']([\w/\.]+)["\']|#include\s+[<"]([\w./]+)[">]', txt)
        src = p.relative_to(root).__str__().replace('/','.')
        for _, name in sc:
            nodes.add(name)
            for m in im:
                edges.append([src, m[0] or m[1]])
graph = {"nodes": list(nodes), "edges": edges}
pathlib.Path('system_matrix.semantics').write_text(json.dumps(graph, indent=2))
