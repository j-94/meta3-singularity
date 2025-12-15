import json
import requests
import random

def mine_rule():
    # Load data
    data = []
    with open("benchmarks/refinement_large.jsonl") as f:
        for line in f:
            data.append(json.loads(line))
    
    # Filter for train split
    train = [d for d in data if d["split"] == "train"]
    
    # Sample 100 examples
    sample = random.sample(train, 100)
    
    # Format prompt
    prompt_data = []
    for d in sample:
        prompt_data.append({
            "features": d["features"],
            "label": d["oracle_label"]
        })
        
    prompt = f"""You are a pattern recognition engine. 
Here are 100 examples of data with features (color, size, weight) and a ground truth label.
Find the EXACT logic that determines the label. 
The logic is likely a disjunction of conjunctions (OR of ANDs).
Pay close attention to the boundaries of 'weight'.

Data:
{json.dumps(prompt_data, indent=2)}

Write a Python boolean expression using variables `color`, `size`, `weight` that predicts the `label` perfectly for ALL examples.
The expression should be a single line.
Examples of format:
(color == "red" and weight > 5.0) or (size == "L" and weight > 7.0)

Return ONLY the python expression string. Do not use markdown blocks.
"""

    # Call Engine
    resp = requests.post(
        "http://127.0.0.1:8080/users/demo/chat",
        headers={"x-api-key": "demo-key-123"},
        json={
            "message": prompt,
            "policy": {
                "gamma_gate": 0.5,
                "time_ms": 60000,
                "max_risk": 0.5,
                "tiny_diff_loc": 500
            }
        }
    )
    
    if resp.status_code != 200:
        print(f"Error: {resp.text}")
        return

    print(f"Full response: {json.dumps(resp.json(), indent=2)}")
    reply = resp.json()["reply"]
    print(f"Engine suggested: {reply}")
    
    # Clean up reply (remove markdown if present)
    expression = reply.strip()
    if expression.startswith("```python"):
        expression = expression.split("\n")[1]
    if expression.startswith("```"):
        expression = expression.split("\n")[1]
    if expression.endswith("```"):
        expression = expression[:-3]
        
    print(f"Cleaned expression: {expression}")
    
    # Write to file
    with open("refined_rule.py", "w") as f:
        f.write(f"""
from typing import Dict, Any

def refined(features: Dict[str, Any], crowd_label: bool) -> bool:
    color = features["color"]
    size = features["size"]
    weight = features["weight"]
    
    return {expression}
""")
    print("Written to refined_rule.py")

if __name__ == "__main__":
    mine_rule()
