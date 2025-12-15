import requests
import json
import random
import time
import os

# Configuration for the "RQACE Mix" (Rule Quality Assessment & Complexity Evaluation)
# Defined areas of the rule space to explore.

RUNS_DIR = "runs/ruliad_impact"
os.makedirs(RUNS_DIR, exist_ok=True)

SCENARIOS = [
    {
        "area": "Biological Growth",
        "desc": "Simple replication",
        "seed": "A",
        "rules": [["A", "AB"], ["B", "A"]],
        "depth": 8
    },
    {
        "area": "Digital Decay",
        "desc": "Binary reduction",
        "seed": "10101",
        "rules": [["10", "0"], ["01", "1"]],
        "depth": 8
    },
    {
        "area": "Chaotic Expansion",
        "desc": "Class 4 complexity (The Divine Candidate)",
        "seed": "A",
        "rules": [["A", "BC"], ["B", "CA"], ["C", "AB"]],
        "depth": 8
    },
    {
        "area": "Cyclic Stagnation",
        "desc": "Infinite loop without growth",
        "seed": "A",
        "rules": [["A", "B"], ["B", "C"], ["C", "A"]],
        "depth": 10
    },
    {
        "area": "Recursive Fibonacci",
        "desc": "Golden ratio density",
        "seed": "0",
        "rules": [["0", "1"], ["1", "00"]],
        "depth": 8
    },
    {
        "area": "Asymmetric Driver",
        "desc": "One-sided rapid expansion",
        "seed": "X",
        "rules": [["X", "XYX"], ["Y", "Y"]],
        "depth": 7
    }
]

print(f"🔮 Generating Downstream Impact Summaries for {len(SCENARIOS)} scenarios...")

results = []

for sc in SCENARIOS:
    print(f"  > Simulating Area: {sc['area']}...")
    payload = {
        "goal_id": "ruliad.kernel",
        "inputs": {
            "seed": sc["seed"],
            "rules": sc["rules"],
            "depth": sc["depth"]
        }
    }
    
    try:
        t0 = time.time()
        res = requests.post("http://127.0.0.1:8080/run", json=payload, timeout=10)
        dt = time.time() - t0
        
        if res.status_code == 200:
            data = res.json()
            manifest = data.get("manifest", {})
            evidence = manifest.get("evidence", {})
            
            # Extract impact metrics
            nodes = evidence.get("states", 0)
            edges = evidence.get("edges", 0)
            run_id = manifest.get("run_id")
            
            # Calculate derived metrics
            density = round(edges / max(1, nodes), 2)
            expansion = "Exponential" if nodes > 100 else "Linear" if nodes > 20 else "Stagnant"
            verdict = "DIVINE" if nodes > 500 else "Mundane"
            
            results.append({
                "scenario": sc,
                "run_id": run_id,
                "nodes": nodes,
                "edges": edges,
                "density": density,
                "expansion": expansion,
                "verdict": verdict,
                "latency": round(dt, 2)
            })
        else:
            print(f"    Failed: {res.status_code}")
            
    except Exception as e:
        print(f"    Error: {e}")

# Generate HTML Viewer
html_rows = ""
for r in results:
    s = r["scenario"]
    row_class = "divine" if r["verdict"] == "DIVINE" else ""
    seed_viz = s['rules']
    
    html_rows += f"""
    <tr class="{row_class}">
        <td class="area">
            <div class="title">{s['area']}</div>
            <div class="desc">{s['desc']}</div>
        </td>
        <td class="rules"><code>{seed_viz}</code></td>
        <td class="metric">{r['nodes']}</td>
        <td class="metric">{r['edges']}</td>
        <td class="metric">{r['density']}</td>
        <td class="impact">
            <span class="tag {r['expansion'].lower()}">{r['expansion']}</span>
        </td>
        <td class="action">
            <a href="/ruliad/{r['run_id']}/index.html" target="_blank" class="btn">View Matrix</a>
        </td>
    </tr>
    """

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Ruliad Impact Viewer</title>
    <style>
        :root {{
            --bg: #09090b;
            --card: #18181b;
            --text: #e4e4e7;
            --accent: #22d3ee;
            --border: #27272a;
        }}
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: var(--bg);
            color: var(--text);
            margin: 0;
            padding: 40px;
        }}
        .container {{ max-width: 1200px; margin: 0 auto; }}
        h1 {{ color: var(--accent); margin-bottom: 10px; }}
        p.subtitle {{ color: #a1a1aa; margin-bottom: 40px; }}
        
        table {{ width: 100%; border-collapse: collapse; }}
        th {{ text-align: left; color: #71717a; font-size: 12px; text-transform: uppercase; padding: 12px; border-bottom: 1px solid var(--border); }}
        td {{ padding: 16px; border-bottom: 1px solid var(--border); vertical-align: middle; }}
        
        .area .title {{ font-weight: bold; color: #f4f4f5; }}
        .area .desc {{ font-size: 12px; color: #71717a; margin-top: 4px; }}
        
        code {{ font-family: monospace; font-size: 11px; color: #d4d4d8; background: #27272a; padding: 4px; border-radius: 4px; display: block; max-width: 200px; overflow-x: auto; }}
        
        .metric {{ font-family: monospace; font-size: 14px; }}
        
        .tag {{ padding: 4px 8px; border-radius: 99px; font-size: 11px; font-weight: bold; text-transform: uppercase; }}
        .tag.exponential {{ background: rgba(34, 211, 238, 0.1); color: #22d3ee; }}
        .tag.linear {{ background: rgba(161, 161, 170, 0.1); color: #a1a1aa; }}
        .tag.stagnant {{ background: rgba(239, 68, 68, 0.1); color: #ef4444; }}
        
        .btn {{ 
            display: inline-block; padding: 6px 12px; 
            background: var(--text); color: var(--bg); 
            text-decoration: none; border-radius: 4px; 
            font-size: 12px; font-weight: bold;
        }}
        .btn:hover {{ opacity: 0.9; }}
        
        tr.divine td {{ background: rgba(34, 211, 238, 0.03); }}
        tr.divine {{ border-left: 2px solid var(--accent); }}
    </style>
</head>
<body>
    <div class="container">
        <h1>Ruliad Matrix: Downstream Impact</h1>
        <p class="subtitle">Comparing complexity yields across different rule areas (The RQACE Mix)</p>
        
        <table>
            <thead>
                <tr>
                    <th>Rule Area</th>
                    <th>Logic Definition</th>
                    <th>States</th>
                    <th>Causal Edges</th>
                    <th>Density</th>
                    <th>Expansion Behavior</th>
                    <th>Matrix</th>
                </tr>
            </thead>
            <tbody>
                {html_rows}
            </tbody>
        </table>
    </div>
</body>
</html>
"""

out_path = f"{RUNS_DIR}/index.html"
with open(out_path, "w") as f:
    f.write(html)

print(f"\n✅ Viewer Generated: {out_path}")
print(f"📊 Access at: http://127.0.0.1:8080/runs/ruliad_impact/index.html")
