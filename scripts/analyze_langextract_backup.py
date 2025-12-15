#!/usr/bin/env python3

import os
import json
from pathlib import Path

def semantic_slice(dirpath):
    """Return minimal but powerful semantic signatures."""
    slices = {}
    for root, _, files in os.walk(dirpath):
        for f in files:
            fp = Path(root)/f
            if fp.suffix in {".py", ".json", ".txt", ".md"}:
                txt = fp.read_text(errors="ignore")
                lines = [ln.strip() for ln in txt.splitlines()][:20] # essence
                key = str(fp.relative_to(dirpath))
                slices[key] = {
                    "signature": hashlib.md5(txt.encode()).hexdigest()[:8],
                    "head": lines,
                    "len": len(txt),
                }
    return slices

if __name__ == "__main__":
    import hashlib, sys
    target = sys.argv[1] if len(sys.argv) > 1 else "langextract-backup"
    sigs = semantic_slice(target)
    out = Path("docs/semantics.json")
    out.write_text(json.dumps(sigs,indent=2))
    print("Semantic map → docs/semantics.json")
