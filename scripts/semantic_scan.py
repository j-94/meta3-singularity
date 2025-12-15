#!/usr/bin/env python3
"""
Vectorized Semantic Scanner
Ingests a repo filesystem and exports a sparse causal tensor
consumable by ruliad.kernel (System Matrix update).
"""
import os, re, json, hashlib, pathlib, subprocess, time
def canonical(p: str) -> str: return str(pathlib.Path(p).resolve())
def content_hash(path: str) -> str:
    with open(path,"rb") as f: return hashlib.blake2b(f.read()).hexdigest()

def gather_repo(root="."):
    root = canonical(root)
    nodes = {}
    for base, _, files in os.walk(root, topdown=True):
        for f in files:
            full = os.path.join(base, f)
            rel = os.path.relpath(full, root)
            if any(rel.startswith(d) for d in {".git", "node_modules"}): continue
            stats = os.stat(full)
            nodes[rel] = {
                "type":"file",
                "ext": pathlib.Path(rel).suffix,
                "size": stats.st_size,
                "hash": content_hash(full),
                "mtime": stats.st_mtime_ns
            }
    return nodes

def code_semantics(files):
    # crude AST token scan; replace with TS parser for prod
    tokens = []
    for rel, meta in files.items():
        if meta["ext"] not in {".js",".ts",".jsx",".tsx",".py"}: continue
        with open(rel) as f:
            blob = f.read()
            imports  = re.findall(r'import.*?["\']([^"\']+)["\']|from\s["\']([^"\']+)["\']', blob)
            exports  = re.findall(r'export\s|exports\s*=|module.exports', blob)
            classes  = re.findall(r'(?:class|interface)\s+([A-Z][a-zA-Z0-9_]*)', blob)
            tokens.append({
                "dep": sorted({(m[0] or m[1]) for m in imports}), # addresses
                "exports": bool(exports),
                "symbols": classes,
                "size": len(blob)
            })
    return tokens

def build_matrix(repo_root: str):
    nodes = gather_repo(repo_root)
    semantics = code_semantics(nodes)
    sys = {
        "timestamp": int(time.time()*1e9),
        "repo": pathlib.Path(repo_root).name,
        "nodes": nodes,
        "semantic": semantics,
    }
    out = "src/vm/SystemMatrix.json"
    pathlib.Path(out).parent.mkdir(parents=True,exist_ok=True)
    with open(out,"w") as fp: json.dump(sys, fp, indent=2, sort_keys=True)
    return out

if __name__ == "__main__":
    import sys
    root = sys.argv[1] if len(sys.argv) > 1 else "j4cob"
    matrix_path = build_matrix(root)
    print(json.dumps({"matrix": matrix_path}))