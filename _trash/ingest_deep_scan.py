import json
import requests
import time
import os

INPUT_FILE = "desktop_deep_scan.jsonl"
MEMORY_API_URL = "http://127.0.0.1:8765/v1/memory/upsert"

def get_tech_tags(content):
    tags = []
    config_files = content.get("config_files", {})
    
    if "package.json" in config_files:
        tags.append("javascript")
        tags.append("node")
        # Simple check for frameworks
        pkg = config_files["package.json"]
        if "react" in pkg: tags.append("react")
        if "next" in pkg: tags.append("nextjs")
        if "typescript" in pkg: tags.append("typescript")
        
    if "cargo.toml" in config_files:
        tags.append("rust")
        
    if "requirements.txt" in config_files or "pyproject.toml" in config_files:
        tags.append("python")
        
    if "Dockerfile" in config_files or "docker-compose.yml" in config_files:
        tags.append("docker")
        
    if ".github/workflows/ci.yml" in config_files:
        tags.append("ci")
        
    return tags

def ingest():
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
                
    print(f"Found {len(repos)} repositories to ingest.")
    
    items = []
    for r in repos:
        path = r["path"]
        content = r["content"]
        
        # Generate deterministic tags
        tech_tags = get_tech_tags(content)
        all_tags = ["desktop_archive", "deep_scan"] + tech_tags
        
        # Construct a rich text representation
        text = f"Repository: {path}\n"
        text += f"Tags: {', '.join(tech_tags)}\n"
        
        if content.get("file_count"):
            text += f"File Count: {content['file_count']}\n"
        
        if content.get("readme"):
            text += f"\nREADME Snippet:\n{content['readme'][:1000]}\n"
            
        if content.get("config_files"):
            text += "\nConfig Files Found:\n"
            for name in content["config_files"]:
                text += f"- {name}\n"
            
        if content.get("log"):
            text += f"\nRecent Git History:\n{content['log']}\n"
             
        items.append({
            "text": text,
            "source": path,
            "tags": all_tags,
            "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        })
        
    # Batch upsert
    batch_size = 10
    total_upserted = 0
    
    print(f"Upserting {len(items)} items to Memory API...")
    
    for i in range(0, len(items), batch_size):
        batch = items[i:i+batch_size]
        try:
            resp = requests.post(MEMORY_API_URL, json={"items": batch})
            if resp.status_code == 200:
                n = resp.json().get("upserted", 0)
                total_upserted += n
                print(f"  Batch {i//batch_size + 1}: Upserted {n} items.")
            else:
                print(f"  Batch {i//batch_size + 1}: Failed ({resp.status_code})")
        except Exception as e:
            print(f"  Batch {i//batch_size + 1}: Error {e}")
            
    print(f"\nTotal items archived: {total_upserted}")

if __name__ == "__main__":
    ingest()
