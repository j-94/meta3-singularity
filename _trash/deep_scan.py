import json
import os
import subprocess
from pathlib import Path

INPUT_FILE = "desktop_git_history.jsonl"
OUTPUT_FILE = "desktop_deep_scan.jsonl"

# Key files that define a project's identity
IDENTITY_FILES = [
    "package.json",
    "cargo.toml",
    "requirements.txt",
    "pyproject.toml",
    "tsconfig.json",
    "deno.json",
    "Makefile",
    "Dockerfile",
    "docker-compose.yml",
    ".github/workflows/ci.yml"
]

def get_file_tree(repo_path):
    try:
        # git ls-files is fast and respects .gitignore
        cmd = ["git", "ls-files"]
        output = subprocess.check_output(cmd, cwd=repo_path, stderr=subprocess.DEVNULL).decode("utf-8")
        files = output.splitlines()
        return files
    except:
        return []

def get_file_content(repo_path, filename):
    try:
        path = Path(repo_path) / filename
        if path.exists():
            return path.read_text(errors="ignore")
    except:
        pass
    return None

def deep_scan():
    if not os.path.exists(INPUT_FILE):
        print(f"Error: {INPUT_FILE} not found.")
        return

    print(f"Loading {INPUT_FILE}...")
    repos = []
    with open(INPUT_FILE) as f:
        for line in f:
            try:
                repos.append(json.loads(line))
            except:
                pass
                
    print(f"Deep scanning {len(repos)} repositories...")
    
    enriched_repos = []
    
    for r in repos:
        path = r["path"]
        print(f"  Scanning {path}...")
        
        # 1. File Tree (Structure)
        files = get_file_tree(path)
        r["content"]["file_tree"] = files[:500] # Cap at 500 files to keep json manageable
        r["content"]["file_count"] = len(files)
        
        # 2. Identity Files (Tech Stack & Config)
        r["content"]["config_files"] = {}
        for f in IDENTITY_FILES:
            if f in files:
                content = get_file_content(path, f)
                if content:
                    r["content"]["config_files"][f] = content
                    
        enriched_repos.append(r)
        
    # Save enriched data
    with open(OUTPUT_FILE, "w") as f:
        for r in enriched_repos:
            f.write(json.dumps(r) + "\n")
            
    print(f"Saved deep scan to {OUTPUT_FILE}")

if __name__ == "__main__":
    deep_scan()
