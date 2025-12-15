import json
import subprocess
import requests
import os
import sys

# Configuration
REPO_LIST_FILE = "desktop_deep_scan.jsonl"
API_URL = "http://127.0.0.1:8080/users/demo/chat"
API_KEY = "demo-key-123"

def call_engine(prompt, system_prompt="You are a helpful assistant."):
    full_prompt = f"{system_prompt}\n\n{prompt}"
    try:
        resp = requests.post(
            API_URL,
            headers={"x-api-key": API_KEY},
            json={
                "message": full_prompt,
                "profile": "reasoning"
            }
        )
        if resp.status_code == 200:
            return resp.json()["reply"]
    except Exception as e:
        print(f"Engine Error: {e}")
    return None

def get_repo_paths():
    paths = []
    if os.path.exists(REPO_LIST_FILE):
        with open(REPO_LIST_FILE) as f:
            for line in f:
                try:
                    data = json.loads(line)
                    paths.append(data["path"])
                except:
                    pass
    return paths

def generate_grep_pattern(question):
    prompt = f"""Convert this natural language query into a single grep (regular expression) pattern to find relevant code.
Query: "{question}"

Output ONLY the regex pattern. Do not include 'grep' command or flags.
Example:
Query: "find where we handle auth"
Output: (auth|login|session)
"""
    pattern = call_engine(prompt, system_prompt="You are a regex expert.")
    if pattern:
        # Clean up
        pattern = pattern.strip().strip('"').strip("'")
        if pattern.startswith("`") and pattern.endswith("`"):
            pattern = pattern.strip("`")
    return pattern

def execute_grep(pattern, paths):
    print(f"Grepping for '{pattern}' across {len(paths)} repositories...")
    results = []
    
    # We'll grep repo by repo to keep context
    for path in paths:
        if not os.path.exists(path):
            continue
            
        try:
            # git grep is faster if it's a git repo
            cmd = ["git", "grep", "-n", "-I", "-E", pattern]
            # Limit to 5 matches per repo to avoid noise
            output = subprocess.check_output(cmd, cwd=path, stderr=subprocess.DEVNULL).decode("utf-8")
            lines = output.splitlines()[:5]
            
            for line in lines:
                results.append(f"{path}/{line}")
                
        except subprocess.CalledProcessError:
            # No matches found
            pass
        except Exception:
            # Fallback to regular grep if not a git repo or other error
            try:
                cmd = ["grep", "-r", "-n", "-I", "-E", pattern, "."]
                output = subprocess.check_output(cmd, cwd=path, stderr=subprocess.DEVNULL).decode("utf-8")
                lines = output.splitlines()[:5]
                for line in lines:
                    results.append(f"{path}/{line}")
            except:
                pass
                
    return results

def synthesize_answer(question, grep_results):
    if not grep_results:
        return "No matching code found."
        
    context = "\n".join(grep_results[:20]) # Limit context
    
    prompt = f"""You are a Technical Lead.
User Question: "{question}"

I have grepped our repositories and found these matches:
{context}

Synthesize a single answer describing how we handle this across our projects.
Cite specific repositories where possible.
"""
    return call_engine(prompt)

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 federated_grep.py <question>")
        return
        
    question = sys.argv[1]
    paths = get_repo_paths()
    
    if not paths:
        print("No repositories found in scan. Run deep_scan.py first.")
        return
        
    print(f"Query: {question}")
    
    # 1. Generate Pattern
    pattern = generate_grep_pattern(question)
    if not pattern:
        print("Failed to generate grep pattern.")
        pattern = question # Fallback
        
    # 2. Execute Grep
    matches = execute_grep(pattern, paths)
    print(f"Found {len(matches)} matches.")
    
    # 3. Synthesize
    print("Synthesizing answer...")
    answer = synthesize_answer(question, matches)
    
    print("\n--- Federated Answer ---")
    print(answer)

if __name__ == "__main__":
    main()
