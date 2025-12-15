import json
import requests
import random
import sys
import traceback

# Configuration
API_URL = "http://127.0.0.1:8080/users/demo/chat"
API_KEY = "demo-key-123"
TRAIN_FILE = "benchmarks/refinement_large.jsonl"
MAX_ITERATIONS = 5
SAMPLE_SIZE = 50

def load_data(split="train"):
    data = []
    with open(TRAIN_FILE) as f:
        for line in f:
            rec = json.loads(line)
            if rec["split"] == split:
                data.append(rec)
    return data

def evaluate_rule(rule_expression, data):
    """
    Returns (accuracy, false_positives, false_negatives)
    """
    # Define safe scope
    allowed_builtins = {"abs": abs, "min": min, "max": max, "round": round}
    
    correct = 0
    fps = []
    fns = []
    
    try:
        compiled = compile(rule_expression, "<rule>", "eval")
    except Exception as e:
        return 0.0, [], [], f"Syntax Error: {e}"

    for d in data:
        features = d["features"]
        label = d["oracle_label"]
        
        # Inject variables
        scope = {**features, "features": features}
        
        try:
            pred = bool(eval(compiled, {"__builtins__": allowed_builtins}, scope))
        except Exception as e:
            return 0.0, [], [], f"Runtime Error: {e}"
            
        if pred == label:
            correct += 1
        elif pred and not label:
            fps.append(d)
        elif not pred and label:
            fns.append(d)
            
    accuracy = correct / len(data)
    return accuracy, fps, fns, None

def call_engine(prompt):
    system_prompt = """You are a Python coding assistant. 
Your task is to output a SINGLE LINE of Python code that evaluates to a boolean.
Do not output "ok", "here is the code", or any other text.
Do not wrap in markdown blocks unless absolutely necessary.
Just output the expression.
Example: (color == "red" and weight > 5)
"""
    
    full_prompt = f"{system_prompt}\n\n{prompt}"
    
    # Retry loop for non-code responses
    for _ in range(3):
        resp = requests.post(
            API_URL,
            headers={"x-api-key": API_KEY},
            json={
                "message": full_prompt,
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
        
        reply = resp.json()["reply"]
        print(f"DEBUG: Raw Reply: {reply}") 
        
        # Extract code block if present
        if "```" in reply:
            lines = reply.split("\n")
            code_lines = []
            in_block = False
            for line in lines:
                if line.strip().startswith("```"):
                    in_block = not in_block
                    continue
                if in_block:
                    code_lines.append(line)
            if code_lines:
                return "\n".join(code_lines).strip()
                
        # If no code block, try to clean up the string
        cleaned = reply.strip()
        if cleaned.startswith("`") and cleaned.endswith("`"):
            cleaned = cleaned.strip("`")
            
        # Heuristic check: does it look like code?
        if any(x in cleaned for x in ["==", ">", "<", "and", "or", "not"]):
            return cleaned
            
        print("Output didn't look like code, retrying...")
        full_prompt += "\n\nError: You did not output a valid boolean expression. Please output ONLY the Python code."
    
    return cleaned

def main():
    print(f"Loading training data from {TRAIN_FILE}...")
    train_data = load_data("train")
    print(f"Loaded {len(train_data)} training examples.")
    
    # Initial Prompt
    sample = random.sample(train_data, SAMPLE_SIZE)
    prompt_data = [{"features": d["features"], "label": d["oracle_label"]} for d in sample]
    
    current_rule = ""
    history = []
    
    print("\n--- Starting Meta-Loop ---")
    
    for i in range(MAX_ITERATIONS):
        print(f"\nIteration {i+1}/{MAX_ITERATIONS}")
        
        if i == 0:
            prompt = f"""You are a pattern recognition engine.
Here are {SAMPLE_SIZE} examples of data with features (color, size, weight) and a ground truth label.
Find the EXACT logic that determines the label.
The logic is likely a combination of conditions on color, size, and weight.

Data:
{json.dumps(prompt_data, indent=2)}

Write a Python boolean expression using variables `color`, `size`, `weight` that predicts the `label` perfectly.
Return ONLY the python expression string.
"""
        else:
            # Feedback loop
            accuracy, fps, fns, err = evaluate_rule(current_rule, train_data)
            
            if err:
                print(f"Previous rule failed: {err}")
                feedback = f"The previous rule `{current_rule}` failed with error: {err}"
            else:
                print(f"Current Accuracy: {accuracy:.4f}")
                if accuracy == 1.0:
                    print("Perfect accuracy achieved!")
                    break
                
                # Sample errors for feedback
                fp_sample = [{"features": d["features"], "label": d["oracle_label"], "prediction": True} for d in random.sample(fps, min(len(fps), 5))]
                fn_sample = [{"features": d["features"], "label": d["oracle_label"], "prediction": False} for d in random.sample(fns, min(len(fns), 5))]
                
                feedback = f"""The previous rule was: `{current_rule}`
Accuracy on full training set: {accuracy:.4f}

It failed on these examples (False Positives - predicted True, should be False):
{json.dumps(fp_sample, indent=2)}

It failed on these examples (False Negatives - predicted False, should be True):
{json.dumps(fn_sample, indent=2)}

Please refine the rule to handle these edge cases while maintaining performance on the original data.
Pay special attention to the exact numerical boundaries for 'weight' combined with 'color' or 'size'.
Return ONLY the refined python boolean expression.
"""

            prompt = feedback

        print("Asking Engine...")
        try:
            candidate = call_engine(prompt)
            print(f"Engine proposed: {candidate}")
            current_rule = candidate
        except Exception as e:
            print(f"Engine call failed: {e}")
            break

    # Final Evaluation
    print("\n--- Final Result ---")
    print(f"Final Rule: {current_rule}")
    acc, _, _, err = evaluate_rule(current_rule, train_data)
    if err:
        print(f"Final rule invalid: {err}")
    else:
        print(f"Final Train Accuracy: {acc:.4f}")
        
        # Write to file
        with open("refined_rule.py", "w") as f:
            f.write(f"""
from typing import Dict, Any

def refined(features: Dict[str, Any], crowd_label: bool) -> bool:
    color = features["color"]
    size = features["size"]
    weight = features["weight"]
    
    return {current_rule}
""")
        print("Written to refined_rule.py")

if __name__ == "__main__":
    main()
