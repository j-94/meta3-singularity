import json
import requests
import sys
import os

API_URL = "http://127.0.0.1:8080/users/demo/chat"
API_KEY = "demo-key-123"
DATA_FILE = "users/demo/threads/t-default.jsonl"

def call_engine(prompt, system_prompt="You are a helpful AI assistant."):
    full_prompt = f"{system_prompt}\n\n{prompt}"
    resp = requests.post(
        API_URL,
        headers={"x-api-key": API_KEY},
        json={
            "message": full_prompt,
            "profile": "reasoning",
            "policy": {
                "gamma_gate": 0.5,
                "time_ms": 60000,
                "max_risk": 0.5,
                "tiny_diff_loc": 500
            }
        }
    )
    if resp.status_code != 200:
        raise Exception(f"API Error: {resp.text}")
    return resp.json()["reply"]

def analyze_repo(repo_entry):
    path = repo_entry["path"]
    content = repo_entry["content"]
    
    print(f"Analyzing {path}...")
    
    prompt = f"""Analyze the following GIT HISTORY for the repository at '{path}'.
Identify the "Dev Profile" (Style & Workflow).

History:
{content['log']}

Sample Commit:
{content['sample_diff']}

Output a JSON object with these keys:
- "tech_stack": inferred languages/frameworks (list of strings)
- "commit_style": e.g. "conventional", "messy", "detailed"
- "workflow": e.g. "direct to main", "PR based"
- "summary": One sentence description of the repo's purpose/style.
"""
    for attempt in range(3):
        try:
            response = call_engine(prompt, system_prompt="You are a JSON generator. You do not speak. You only output valid JSON.")
            print(f"DEBUG: Response for {path} (attempt {attempt+1}):\n{response}")
            
            if response.strip().lower() in ["ok", "done", "received"]:
                print("Engine returned acknowledgement instead of data. Retrying...")
                continue

            # Clean up response if it contains markdown code blocks
            json_str = response
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0].strip()
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0].strip()
                
            return json.loads(json_str)
        except Exception as e:
            print(f"Error parsing JSON on attempt {attempt+1}: {e}")
            
    print(f"Failed to analyze {path} after 3 attempts.")
    return None

def main():
    input_file = "desktop_git_history.jsonl"
    if not os.path.exists(input_file):
        print(f"Error: {input_file} not found. Run scan_desktop.py first.")
        return

    print(f"Loading history from {input_file}...")
    repos = []
    with open(input_file) as f:
        for line in f:
            repos.append(json.loads(line))
            
    # Limit to 5 for this demo run to save time/tokens
    repos = repos[:5]
    print(f"Analyzing {len(repos)} repositories...")
    
    profile_map = {}
    
    for repo in repos:
        profile = analyze_repo(repo)
        if profile:
            profile_map[repo["path"]] = profile
            
    output_file = "profiles/universal_profile_map.json"
    with open(output_file, "w") as f:
        json.dump(profile_map, f, indent=2)
        
    print(f"\nSaved Universal Profile Map to {output_file}")
    
    # Print a summary
    print("\n--- Universal Profile Summary ---")
    for path, profile in profile_map.items():
        print(f"\nRepo: {path}")
        print(f"  Stack: {', '.join(profile.get('tech_stack', []))}")
        print(f"  Style: {profile.get('commit_style')}")
        print(f"  Summary: {profile.get('summary')}")

if __name__ == "__main__":
    os.makedirs("profiles", exist_ok=True)
    main()
