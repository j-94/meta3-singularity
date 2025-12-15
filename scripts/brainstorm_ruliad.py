import requests
import json
import random
import time

# "Brainstorming" the RQACE Rule Mix
# We want to find the top 20% of rules that produce 80% of the complexity.

SEEDS = ["A", "B", "AB", "ABA", "0", "1", "10", "101"]

# Mix of simple, balanced, and unbalanced rules
RULE_SETS = [
    [["A", "AB"], ["B", "A"]],               # Fibonacci-like
    [["A", "AA"], ["AA", "A"]],              # Growth
    [["A", "B"], ["B", "C"], ["C", "A"]],     # Cycle
    [["0", "1"], ["1", "00"]],                # Binary bloat
    [["0", "11"], ["1", "0"]],                # Uneven substitution
    [["A", "BC"], ["B", "CA"], ["C", "AB"]],  # 3-way chaotic
    [["X", "XY"], ["Y", "Y"]],                # One-sided
    [["10", "0"], ["0", "101"]],              # Class 3-ish
]

RESULTS = []

print(f"🧠 Brainstorming {len(RULE_SETS)} Ruliad configurations...")
print(f"🎯 Target: Find the 20% of rules generating the Matrix effects.\n")

for i, rules in enumerate(RULE_SETS):
    seed = random.choice(SEEDS)
    # Filter seed to match alphabet of rules
    alphabet = set("".join([r[0] + r[1] for r in rules]))
    valid_seed = "".join([c for c in seed if c in alphabet])
    if not valid_seed: valid_seed = rules[0][0]

    payload = {
        "goal_id": "ruliad.kernel",
        "inputs": {
            "seed": valid_seed,
            "rules": rules,
            "depth": 8
        }
    }

    try:
        t0 = time.time()
        res = requests.post("http://127.0.0.1:8080/run", json=payload, timeout=5)
        dt = time.time() - t0
        
        if res.status_code == 200:
            data = res.json()
            evidence = data.get("manifest", {}).get("evidence", {})
            nodes = evidence.get("states", 0)
            edges = evidence.get("edges", 0)
            run_id = data.get("manifest", {}).get("run_id")
            
            RESULTS.append({
                "run_id": run_id,
                "rules": rules,
                "seed": valid_seed,
                "nodes": nodes,
                "edges": edges,
                "complexity": edges / max(1, nodes)
            })
            print(f"  [Run {i+1}] Rule: {rules} -> {nodes} Nodes, {edges} Edges")
        else:
            print(f"  [Run {i+1}] Failed: {res.text}")

    except Exception as e:
        print(f"  [Run {i+1}] Error: {e}")

# Visualization of the 20/80
print("\n📊 The Pareto Analysis (20/80 Mix):")
RESULTS.sort(key=lambda x: x["nodes"], reverse=True)

total_nodes = sum(r["nodes"] for r in RESULTS)
running_sum = 0
found_80 = False

for i, r in enumerate(RESULTS):
    running_sum += r["nodes"]
    pct = (running_sum / total_nodes) * 100
    prefix = "⭐ TOP 20%" if i < len(RESULTS) * 0.2 else "  "
    
    print(f"{prefix} | {r['nodes']:4d} Nodes | Rule: {r['rules']}")
    
    if pct >= 80 and not found_80:
        print("-" * 60 + " (80% of Complexity Threshold) ")
        found_80 = True

top_run_id = RESULTS[0]['run_id']
print(f"\n🔮 Viewing the Divine Matrix (Top Result):")
print(f"   http://127.0.0.1:8080/ruliad/{top_run_id}/index.html")
