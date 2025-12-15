#!/usr/bin/env python3
# Semantic-Bbox: ultra-minimal signature extraction for the DONKEY artifact.
import pathlib, json, re, hashlib
root = pathlib.Path('./DONKEY-v0-13')
def sig(p):
    if not p.exists():
        return None
    sha = hashlib.sha256(p.read_bytes()).hexdigest()[:8]
    lang = {'.py': 'Python', '.js': 'JS', '.ts': 'TS', '.rs': 'Rust', '.go': 'Go', '.c': 'C', '.h': 'C', '.cpp': 'C++', '.cc': 'C++'}.get(p.suffix, 'Text')
    return {"path": str(p.relative_to(root)), "sha256": sha, "lang": lang, "size": p.stat().st_size}

files = sorted(sig(p) for p in root.rglob('*') if p.is_file())
meta = {"repo": "DONKEY-v0-13", "volatile": True, "files": [f for f in files if f]}
open("map.json", "w").write(json.dumps(meta, indent=None))
print(json.dumps(meta, indent=2))