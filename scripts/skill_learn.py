import sys
import json
import argparse
import os
import uuid

# MOCK LLM (For Demo) - In production this calls OpenAI/Anthropic
def mock_llm_extract_skill(task, result):
    # Simulated Intelligence
    name = task.split()[0].upper() + "_SKILL"
    return {
        "name": name,
        "description": f"Standardized capability to {task}",
        "trigger_phrases": [task, task.replace("Create", "Generate"), f"How to {task}"],
        "ops": [
            {"op": "print", "msg": f"Executing learned skill for {task}"}
        ]
    }

def learn_skill(run_id, output_dir="skills"):
    print(f"🧠 Learning Skill from Run {run_id}...")
    
    # 1. Find the Run
    found_rec = None
    with open("trace/receipts.jsonl", "r") as f:
        for line in f:
            rec = json.loads(line)
            if rec.get("run_id") == run_id:
                found_rec = rec
                break
    
    if not found_rec:
        print(f"❌ Run {run_id} not found.")
        return

    # 2. Extract Skill (LLM)
    skill_data = mock_llm_extract_skill(found_rec.get("task"), found_rec.get("best"))
    skill_data["provenance"] = {"run_id": run_id, "accuracy": 1.0}
    
    # 3. Save
    os.makedirs(output_dir, exist_ok=True)
    filename = f"{output_dir}/{skill_data['name']}_{run_id}.json"
    
    with open(filename, "w") as f:
        json.dump(skill_data, f, indent=2)
        
    print(f"✅ Skill Crystalized: {filename}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--run_id", required=True)
    args = parser.parse_args()
    learn_skill(args.run_id)
