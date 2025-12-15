import json
import os
from collections import Counter
from datetime import datetime

UTIR_FILE = "/Users/jobs/Desktop/runs/utir/unified_utir.jsonl"
DESKTOP_SCAN_FILE = "desktop_git_history.jsonl"

def load_jsonl(filepath):
    data = []
    if not os.path.exists(filepath):
        print(f"Warning: {filepath} not found.")
        return data
    with open(filepath) as f:
        for line in f:
            try:
                data.append(json.loads(line))
            except:
                pass
    return data

def analyze_utir():
    print(f"Analyzing {UTIR_FILE}...")
    events = load_jsonl(UTIR_FILE)
    print(f"Total events: {len(events)}")
    
    # 1. Basic Stats
    sources = Counter(e.get("source") for e in events)
    types = Counter(e.get("type") for e in events)
    roles = Counter(e.get("role") for e in events)
    
    print("\n--- Sources ---")
    for k, v in sources.most_common():
        print(f"{k}: {v}")
        
    print("\n--- Types ---")
    for k, v in types.most_common():
        print(f"{k}: {v}")
        
    print("\n--- Roles (Top 10) ---")
    for k, v in roles.most_common(10):
        print(f"{k}: {v}")
        
    # 2. Path Analysis
    paths = set()
    for e in events:
        meta = e.get("meta", {})
        if meta and "path" in meta:
            paths.add(meta["path"])
            
    print(f"\n--- Unique Paths in UTIR ({len(paths)}) ---")
    for p in sorted(list(paths))[:20]:
        print(p)
        
    # 3. Correlation with Desktop Scan
    print("\n--- Correlation with Desktop Repos ---")
    desktop_repos = load_jsonl(DESKTOP_SCAN_FILE)
    repo_paths = set(r["path"] for r in desktop_repos)
    
    matches = 0
    for p in paths:
        # Check if any repo path is a substring of the UTIR path
        for rp in repo_paths:
            if rp in p:
                matches += 1
                # print(f"Match: {p} -> {rp}")
                break
                
    print(f"UTIR paths matching known Desktop repos: {matches} / {len(paths)}")

if __name__ == "__main__":
    analyze_utir()
