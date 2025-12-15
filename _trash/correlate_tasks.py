import json
import os

UTIR_FILE = "/Users/jobs/Desktop/runs/utir/unified_utir.jsonl"
DESKTOP_SCAN_FILE = "desktop_git_history.jsonl"

def load_jsonl(filepath):
    data = []
    if not os.path.exists(filepath):
        return data
    with open(filepath) as f:
        for line in f:
            try:
                data.append(json.loads(line))
            except:
                pass
    return data

def correlate():
    # 1. Extract Tasks from UTIR
    utir_events = load_jsonl(UTIR_FILE)
    tasks = set()
    for e in utir_events:
        if e.get("type") == "TASK_START" and e.get("text"):
            tasks.add(e.get("text"))
            
    print(f"Found {len(tasks)} unique tasks in UTIR:")
    for t in tasks:
        print(f"  - {t}")
        
    # 2. Search for these tasks in Desktop Git History
    desktop_repos = load_jsonl(DESKTOP_SCAN_FILE)
    print(f"\nSearching {len(desktop_repos)} repositories for task-related keywords...")
    
    hits = {}
    
    for task in tasks:
        keywords = [w for w in task.split() if len(w) > 3] # simple keyword extraction
        print(f"\nTask: '{task}' -> Keywords: {keywords}")
        
        for repo in desktop_repos:
            path = repo["path"]
            log = repo["content"].get("log", "").lower()
            
            # Check if any keyword is in the log
            # We want at least 2 keywords to match to be somewhat confident
            matches = [k for k in keywords if k.lower() in log]
            
            if len(matches) >= 2:
                if path not in hits:
                    hits[path] = []
                hits[path].append((task, matches))
                # print(f"  Match in {path}: {matches}")

    print("\n--- Correlation Results ---")
    if not hits:
        print("No strong correlations found.")
    else:
        for path, matches in hits.items():
            print(f"\nRepo: {path}")
            for task, keywords in matches:
                print(f"  Likely related to: '{task}' (Matched: {keywords})")

if __name__ == "__main__":
    correlate()
