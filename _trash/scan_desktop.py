import os
import subprocess
import json
import concurrent.futures
from pathlib import Path

# Configuration
ROOT_DIR = "/Users/jobs/Desktop"
OUTPUT_FILE = "profiles/universal_profile_map.json"
MAX_REPOS = 200  # Increased limit
MAX_WORKERS = 10

def find_git_repos(root_dir):
    """Finds all git repositories under the root directory."""
    print(f"Scanning for git repos in {root_dir}...")
    repos = []
    try:
        # Use find command for speed, maxdepth 3 to catch github/repo
        cmd = ["find", root_dir, "-maxdepth", "3", "-name", ".git", "-type", "d"]
        output = subprocess.check_output(cmd).decode("utf-8")
        for line in output.splitlines():
            repo_path = str(Path(line).parent)
            repos.append(repo_path)
    except Exception as e:
        print(f"Error finding repos: {e}")
    
    return list(set(repos))

def get_repo_details(repo_path):
    """Extracts git log, sample diff, and README content."""
    result = {
        "path": repo_path,
        "valid": False,
        "log": "",
        "sample_diff": "",
        "readme": "",
        "error": None
    }
    
    try:
        # Get log
        log_cmd = ["git", "--no-pager", "log", "-n", "10", "--pretty=format:%h|%an|%s"]
        log_output = subprocess.check_output(log_cmd, cwd=repo_path, stderr=subprocess.DEVNULL).decode("utf-8")
        result["log"] = log_output
        
        # Get a sample diff (last non-merge commit)
        commit_hash = None
        for line in log_output.split("\n"):
            parts = line.split("|")
            if len(parts) >= 3 and not parts[2].startswith("Merge"):
                commit_hash = parts[0]
                break
                
        if commit_hash:
            diff_cmd = ["git", "--no-pager", "show", commit_hash, "--stat"]
            diff_output = subprocess.check_output(diff_cmd, cwd=repo_path, stderr=subprocess.DEVNULL).decode("utf-8")
            result["sample_diff"] = diff_output
            
        # Get README
        readme_path = Path(repo_path) / "README.md"
        if readme_path.exists():
            with open(readme_path, "r", errors="ignore") as f:
                # Read first 2KB or 50 lines
                content = f.read(2048)
                result["readme"] = content
                
        result["valid"] = True
        
    except Exception as e:
        result["error"] = str(e)
        
    return result

def analyze_repo_profile(repo_data):
    """Calls the Engine to analyze the repo history and extract a profile."""
    if not repo_data["valid"]:
        return None

    prompt = f"""Analyze the following GIT HISTORY for the repository at '{repo_data['path']}'.
Identify the "Dev Profile" (Style & Workflow).

History:
{repo_data['log']}

Sample Commit:
{repo_data['sample_diff']}

Output a JSON object with these keys:
- "tech_stack": inferred languages/frameworks
- "commit_style": e.g. "conventional", "messy", "detailed"
- "workflow": e.g. "direct to main", "PR based"
- "summary": One sentence description of the repo's purpose/style.
"""
    
    # We need to import call_engine from align_profile or redefine it
    # For simplicity, I'll assume we can import it or mock it. 
    # Here I will use a placeholder that would be replaced by the actual call.
    # In the real run, we will use the `call_engine` function.
    return prompt 

def main():
    repos = find_git_repos(ROOT_DIR)
    print(f"Found {len(repos)} repositories.")
    
    repos = repos[:MAX_REPOS] # Limit for this run
    
    results = []
    
    # 1. Extract Data (Parallel)
    print("Extracting git history...")
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        future_to_repo = {executor.submit(get_repo_details, repo): repo for repo in repos}
        for future in concurrent.futures.as_completed(future_to_repo):
            data = future.result()
            if data["valid"]:
                results.append(data)
                print(f"  [OK] {data['path']}")
            else:
                print(f"  [FAIL] {data['path']}: {data.get('error')}")

    print(f"Successfully extracted history for {len(results)} repos.")
    
    # 2. Save Intermediate Data (The "UTIR" for Desktop)
    utir_data = []
    for r in results:
        utir_data.append({
            "source": "desktop_scan",
            "type": "git_history",
            "path": r["path"],
            "content": r
        })
        
    with open("desktop_git_history.jsonl", "w") as f:
        for entry in utir_data:
            f.write(json.dumps(entry) + "\n")
            
    print(f"Saved raw history to desktop_git_history.jsonl")

if __name__ == "__main__":
    main()
