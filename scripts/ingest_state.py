import yaml
import json
import os
import glob
import re

# GRAPH INGESTOR
# "Loading the State back into the Graph"
# Scans memory (trace) and body (scripts) to populate the Manifest.

MANIFEST = "hyper_graph.yaml"
TRACE_FILE = "trace/receipts.jsonl"

def redact_secrets(text):
    if not isinstance(text, str): return str(text)
    # Entropy Sanitation (Redact Secrets)
    patterns = [
        (r'sk-[a-zA-Z0-9]{20,}', 'sk-[REDACTED]'),
        (r'ghp_[a-zA-Z0-9]{20,}', 'ghp_[REDACTED]'),
        (r'gsk_[a-zA-Z0-9]{20,}', 'gsk_[REDACTED]'),
        (r'xoxb-[a-zA-Z0-9-]{10,}', 'xoxb-[REDACTED]'),
        (r'ey[a-zA-Z0-9]{20,}', 'jwt-[REDACTED]')
    ]
    for pat, repl in patterns:
        text = re.sub(pat, repl, text)
    return text

def load_manifest():
    if os.path.exists(MANIFEST):
        with open(MANIFEST, "r") as f:
            return yaml.safe_load(f)
    return {"nodes": []}

def save_manifest(data):
    with open(MANIFEST, "w") as f:
        yaml.dump(data, f, sort_keys=False)
    print(f"💾 Graph Persisted to {MANIFEST}")

def ingest_trace(graph):
    # Turn History into Knowledge Nodes
    if not os.path.exists(TRACE_FILE):
        return
        
    print("🔍 Scanning Trace History...")
    new_nodes = 0
    with open(TRACE_FILE, "r") as f:
        for line in f:
            try:
                rec = json.loads(line)
                
                # Normalize Data
                if "text" in rec and "task" not in rec:
                     # Legacy Chat Format
                     run_id = rec.get("ts", "legacy") or "legacy"
                     task = redact_secrets(rec.get("text", ""))
                     title = rec.get("title", "chat")
                     reply = " [Archived Memory]"
                     label = f"CHAT_{title[:15]}"
                else:
                     # Modern NStar Receipt
                     run_id = rec.get("run_id", "0")
                     task = redact_secrets(rec.get("task", "unknown"))
                     reply = redact_secrets(rec.get("best", ""))
                     label = f"MEM_{run_id[:6]}"
                
                # Check collision
                nid = int(hash(task + run_id)) % 5000 + 2000 
                
                # Dedupe
                if any(n['id'] == nid for n in graph['nodes']):
                    continue

                # Create Memory Node
                node = {
                    "id": nid,
                    "label": label.upper().replace(" ", "_").replace("-","_"),
                    "behavior": f"Recall: {task[:50]}...",
                    "edges": [
                        {
                            "signal": f"recall {label.lower()}",
                            "response": f"Memory '{label}': {task[:100]}... >> {reply[:50]}...",
                            "ops": []
                        }
                    ]
                }
                graph['nodes'].append(node)
                new_nodes += 1
            except Exception as e:
                # print(f"Skipping line: {e}")
                pass
    print(f"✅ Ingested {new_nodes} Memory/Chat Nodes (Sanitized).")

def ingest_capabilities(graph):
    # Turn Scripts into Ability Nodes
    print("🔍 Scanning Capabilities (Scripts)...")
    scripts = glob.glob("scripts/*.py")
    new_nodes = 0
    
    for script in scripts:
        name = os.path.basename(script)
        nid = int(hash(name)) % 1000 + 3000
        
        if any(n['id'] == nid for n in graph['nodes']):
            continue
            
        node = {
            "id": nid,
            "label": f"TOOL_{name.upper().replace('.PY','')}",
            "behavior": f"Executes {name}",
            "edges": [
                {
                    "signal": f"run {name}",
                    "response": f"Executing capability {name}...",
                    "ops": [
                        {
                            "op": "exec",
                            "cmd": "python3",
                            "args": [script]
                        }
                    ]
                }
            ]
        }
        graph['nodes'].append(node)
        new_nodes += 1
        
    print(f"✅ Ingested {new_nodes} Capability Nodes.")

if __name__ == "__main__":
    graph = load_manifest()
    
    # 1. Load History
    ingest_trace(graph)
    
    # 2. Load Abilities
    ingest_capabilities(graph)
    
    save_manifest(graph)
    print("\n✨ State Loaded. usage: python3 scripts/cli.py 'run demo_api.py'")
