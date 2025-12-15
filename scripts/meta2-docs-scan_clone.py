#!/usr/bin/env python3
import os, json, subprocess, pathlib
repo = "https://github.com/starkware-libs/meta2-docs-scan.git"
clone_dir = pathlib.Path("tmp/meta2-docs-scan")
if not clone_dir.exists():
    subprocess.run(["git", "clone", "--depth", "1", repo, str(clone_dir)], check=True)

# Extract filemap
filemap = {str(f.relative_to(clone_dir)): str(f) for f in clone_dir.rglob("*") if f.is_file()}

# Simple semantic parser
semantics = []
for rel, abs_p in filemap.items():
    if abs_p.endswith(('.md', '.mdx')):
        with open(abs_p, encoding='utf-8') as fh:
            t = fh.read().splitlines()
        headers = [ln.strip() for ln in t if ln.startswith('#')]
        semantics.append({"file": rel, "headers": headers, "size": len(t)})

# Write artifact
out = pathlib.Path("tmp/meta2_docs_semantics.json")
out.parent.mkdir(exist_ok=True, parents=True)
out.write_text(json.dumps(semantics, indent=2))
print(out)}
