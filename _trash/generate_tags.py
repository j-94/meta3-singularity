import json
import requests
import os

INPUT_FILE = "desktop_deep_scan.jsonl"
API_URL = "http://127.0.0.1:8080/users/demo/chat"
API_KEY = "demo-key-123"

def call_engine(prompt):
    try:
        resp = requests.post(
            API_URL,
            headers={"x-api-key": API_KEY},
            json={
                "message": prompt,
                "profile": "reasoning"
            }
        )
        if resp.status_code == 200:
            return resp.json()["reply"]
    except:
        pass
    return None

def generate_tags():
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
                
    # Process a subset for demo speed
    sample_repos = repos[:5] 
    print(f"Generating tags for {len(sample_repos)} repositories...")
    
    for r in sample_repos:
        path = r["path"]
        content = r["content"]
        
        # Prepare context
        context = f"Path: {path}\n"
        if content.get("readme"):
            context += f"README:\n{content['readme'][:500]}\n"
        
        config_files = content.get("config_files", {}).keys()
        if config_files:
            context += f"Config Files: {', '.join(config_files)}\n"
            
        prompt = f"""Analyze this repository context and output a JSON list of 3-5 semantic tags.
Tags should be lowercase, hyphenated, and descriptive (e.g., "frontend", "agent-framework", "rust-crate").

Context:
{context}

Output ONLY the JSON list.
"""
        print(f"\nAnalyzing {path}...")
        tags_json = call_engine(prompt)
        
        if tags_json:
            print(f"  Tags: {tags_json}")
            # In a real run, we would save these back to the JSONL
        else:
            print("  Failed to generate tags.")

if __name__ == "__main__":
    generate_tags()
