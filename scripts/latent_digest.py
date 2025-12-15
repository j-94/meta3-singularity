import os
import json
import glob
import argparse
import asyncio
import aiohttp
from pathlib import Path

# THE LATENT DIGEST PROCESS
# 1. Scan the Substrate (Filesystem)
# 2. Transmit to the Engine (nstar/run)
# 3. Aggregate the "Essence" into a Master Prompt

ENGINE_URL = "http://localhost:8080/nstar/run"

async def digest_file(session, file_path):
    print(f"⚡️ Digesting: {file_path}")
    try:
        with open(file_path, "r") as f:
            content = f.read()
            
        # Optimization: Skip large files or non-text
        if len(content) > 100000:
            return None
            
        # The Declarative Task
        task = f"""
        Analyze the following file content from '{file_path}'.
        Extract any 'System Rules', 'Axioms', 'Architecture Patterns', or 'Prompt Instructions' defined or implied here.
        Return ONLY the extracted rules as bullet points.
        
        File Content:
        {content[:20000]}
        """
        
        async with session.post(ENGINE_URL, json={"task": task}) as resp:
            if resp.status == 200:
                data = await resp.json()
                return data.get("result", "")
    except Exception as e:
        print(f"❌ Failed to digest {file_path}: {e}")
    return None

async def main(target_dir):
    # 1. Gather Files
    files = []
    extensions = ["**/*.md", "**/*.rs", "**/*.py", "**/*.json"]
    for ext in extensions:
        files.extend(glob.glob(os.path.join(target_dir, ext), recursive=True))
        
    # Filter out trash, git, node_modules
    clean_files = [f for f in files if not any(x in f for x in ["_trash", ".git", "node_modules", "target", "venv"])]
    
    print(f"🔍 Found {len(clean_files)} files in {target_dir}")
    
    # 2. Parallel Digestion (The Latent Speed)
    essences = []
    async with aiohttp.ClientSession() as session:
        tasks = [digest_file(session, f) for f in clean_files[:50]] # Limit to 50 for demo speed
        results = await asyncio.gather(*tasks)
        essences = [r for r in results if r]

    print(f"✅ Extracted {len(essences)} Micro-Prompts.")
    
    # 3. Final Synthesis (The System Prompt)
    if essences:
        synthesis_task = f"""
        You are the Architect. I have analyzed {len(essences)} files from the codebase.
        Here are the extracted rules and patterns from each:
        
        {json.dumps(essences)}
        
        Construct a FINAL SINGLE SYSTEM PROMPT (Markdown) that embodies the entire philosophy, architecture, and constraints of this project.
        It must be definitive.
        """
        
        print("🧠 Synthesizing Master Prompt...")
        async with aiohttp.ClientSession() as session:
             async with session.post(ENGINE_URL, json={"task": synthesis_task}) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    final_prompt = data.get("result", "")
                    
                    with open("PROMPT_MASTER.md", "w") as f:
                        f.write(final_prompt)
                    print("🏆 PROMPT_MASTER.md created.")
                else:
                    print("❌ Synthesis failed.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--path", default=".")
    args = parser.parse_args()
    asyncio.run(main(args.path))
