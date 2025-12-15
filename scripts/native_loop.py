import os
import json
import requests
import sys

# META6 NATIVE LOOP
# Pure Python implementation of the Causal Loop + Universal Actuator
# Bypasses compiled binaries for direct LM interaction.

API_KEY = os.environ.get("OPENROUTER_API_KEY") or os.environ.get("OPENAI_API_KEY")
MODEL = "anthropic/claude-3.5-sonnet" # or "gpt-4o"
API_URL = "https://openrouter.ai/api/v1/chat/completions"

def call_llm(system, user):
    if not API_KEY:
        print("❌ No API Key found in environment.")
        return None
        
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    data = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user}
        ],
        "response_format": {"type": "json_object"}
    }
    
    try:
        print(f"📡 Transmitting to {MODEL}...")
        resp = requests.post(API_URL, headers=headers, json=data, timeout=30)
        resp.raise_for_status()
        return resp.json()['choices'][0]['message']['content']
    except Exception as e:
        print(f"❌ LLM Call Failed: {e}")
        return None

def execute_ops(ops):
    for op in ops:
        kind = op.get("op")
        if kind == "write":
            path = op.get("path")
            content = op.get("content")
            print(f"📝 Writing to {path}...")
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as f:
                f.write(content)
        elif kind == "exec":
            cmd = op.get("cmd")
            args = op.get("args", [])
            print(f"⚙️ Executing: {cmd} {args}")
            os.system(f"{cmd} {' '.join(args)}")

def main():
    task = sys.argv[1] if len(sys.argv) > 1 else "Status Check"
    
    # 1. Load Brain
    with open("prompts/META_OMNI.md", "r") as f:
        system_prompt = f.read()
    
    # 2. Cognition
    response_str = call_llm(system_prompt, task)
    if not response_str:
        return
        
    # 3. Parse
    try:
        response = json.loads(response_str)
        print(json.dumps(response, indent=2))
        
        # 4. Act
        if "ops" in response:
            print("🔧 Executing Ops...")
            execute_ops(response["ops"])
            
    except json.JSONDecodeError:
        print("❌ Invalid JSON received from LLM")
        print(response_str)

if __name__ == "__main__":
    main()
