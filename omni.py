#!/usr/bin/env python3
"""
OMNI - The Simplest Possible Agent
Just: prompt + LLM + tools. No compilation needed.

Usage: python3 omni.py "your message here"
       python3 omni.py  # interactive mode
"""
import os, json, subprocess, sys
from pathlib import Path

API_URL = "https://openrouter.ai/api/v1/chat/completions"
API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
MODEL = os.environ.get("OPENROUTER_MODEL", "moonshotai/kimi-k2")

SYSTEM = """You are OMNI. Respond in JSON:
{"reply": "...", "capabilities": [{"cap": "write", "path": "...", "content": "..."}]}

Capabilities: write (path,content), run (cmd), read (path)
If just chatting, capabilities=[]"""

history = []

def call_llm(messages):
    import urllib.request
    req = urllib.request.Request(API_URL, 
        data=json.dumps({"model": MODEL, "messages": messages, "response_format": {"type": "json_object"}}).encode(),
        headers={"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read())["choices"][0]["message"]["content"]
    except Exception as e:
        return json.dumps({"reply": f"LLM Error: {e}", "capabilities": []})

def execute(caps):
    observations = []
    for c in caps:
        if c.get("cap") == "write":
            Path(c["path"]).parent.mkdir(parents=True, exist_ok=True)
            Path(c["path"]).write_text(c["content"])
            observations.append(f"✓ Wrote {c['path']} ({len(c['content'])} chars)")
        elif c.get("cap") == "run":
            result = subprocess.run(c["cmd"], shell=True, capture_output=True, text=True)
            out = (result.stdout + result.stderr)[:500]
            observations.append(f"▶ Ran '{c['cmd']}' → {out}")
        elif c.get("cap") == "read":
            content = Path(c["path"]).read_text()[:500]
            observations.append(f"📄 Read {c['path']}: {content}")
    return observations

def chat(msg):
    history.append({"role": "user", "content": msg})
    
    max_turns = 10
    for _ in range(max_turns):
        resp_str = call_llm([{"role": "system", "content": SYSTEM}] + history)
        try:
            resp = json.loads(resp_str)
        except:
            print(f"❌ JSON Parse Error: {resp_str}")
            break
            
        history.append({"role": "assistant", "content": json.dumps(resp)})
        print(f"\n🤖 {resp.get('reply', resp)}")
        
        caps = resp.get("capabilities", [])
        if not caps:
            break
            
        observations = execute(caps)
        
        # FEEDBACK LOOP: Inject observations back into context
        if observations:
            obs_text = "OBSERVATIONS:\n" + "\n".join(observations)
            history.append({"role": "system", "content": obs_text})
            print(f"📊 Observations fed back to context. Looping...")
        else:
            break

if __name__ == "__main__":
    print(f"DEBUG: Starting OMNI. Args: {len(sys.argv)}")
    print(f"DEBUG: API Key present: {bool(API_KEY)}")
    if len(sys.argv) > 1:
        print(f"DEBUG: Entering chat with args: {sys.argv[1:]}")
        chat(" ".join(sys.argv[1:]))
    else:
        print("OMNI - Just chat. Type 'exit' to quit.")
        while True:
            try:
                msg = input("\n> ")
                if msg.lower() in ("exit", "quit"): break
                chat(msg)
            except (KeyboardInterrupt, EOFError): break
