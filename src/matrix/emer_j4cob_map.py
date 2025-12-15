#!/usr/bin/env python3
# emer-j4cob → System Matrix Semantic Inject

import os, re, math, ast, json
from pathlib import Path

def semantic_scan(root: Path, ignore=('.git', '__pycache__', '.pytest_cache')) -> list[dict]:
    nodes, edges = [], []
    for path in root.rglob('*'):
        if any(p in str(path) for p in ignore) or not path.is_file():
            continue
        # extract
        lang = path.suffix[1:] if path.suffix else 'txt'
        raw = path.read_text(errors='ignore')
        # meta
        meta = {'file': str(path.relative_to(root)), 'lang': lang, 'size': path.stat().st_size}
        # intent
        intent = re.findall(r'(?:class|def)\s+(\w+)', raw) + re.findall(r'(#|//)\s*(.*)', raw)
        meta['tokens'] = intent
        nodes.append(meta)
        # linkage
        for word in intent:
            if isinstance(word, tuple):
                word = word[1]
            edges.append((meta['file'], word.strip(), 'imports/mentions'))
    # alien: eigenvector centrality on tokens
    tokens = sorted(set(e[1] for e in edges))
    idx = {t: i for i, t in enumerate(tokens)}
    M = [[0]*len(tokens) for _ in tokens]
    for f, t, _ in edges:
        if f in idx and t in idx:  # cheat-force align
            j = idx[t]
            M[idx[t]][j] += 1
    # power-iteration
    v = [1]*len(tokens)
    for _ in range(10):
        v = [sum(M[i][j]*v[j] for j in range(len(tokens))) for i in range(len(tokens))]
    semantic_rank = {tokens[i]: v[i] for i in range(len(tokens)) if v[i]>0}
    center = sorted(semantic_rank.items(), key=lambda x: -x[1])[0][0]
    return {'nodes': nodes, 'edges': edges, 'semantic_rank': semantic_rank, 'center': center}

def matrix_update(map_data: dict) -> dict:
    matrix = {
        "name": "emer-j4cob",
        "center": map_data['center'],
        "rank": map_data['semantic_rank'],
        "dimensions": {"nodes": len(map_data['nodes']), "edges": len(map_data['edges'])},
        "kernel": [[e[0], e[1]] for e in map_data['edges'][:50]]  # 1hop
    }
    return matrix

if __name__ == "__main__":
    repo = Path('../emer-j4cob')  # surface to repository
    data = semantic_scan(repo)
    matrix = matrix_update(data)
    Path('src/matrix/emer_j4cob.json').write_text(json.dumps(matrix, indent=2))
    print("✅ Semantic Matrix written to src/matrix/emer_j4cob.json")