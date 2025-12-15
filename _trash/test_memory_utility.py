import requests
import json
import time

API_URL = "http://127.0.0.1:8080/users/demo/chat"
API_KEY = "demo-key-123"
MEMORY_URL = "http://127.0.0.1:8765/v1/memory/query"

def call_engine(prompt, context=None):
    system_prompt = "You are a helpful assistant."
    if context:
        system_prompt += f"\n\nCONTEXT FROM MEMORY:\n{context}"
        
    full_prompt = f"{system_prompt}\n\nUser Question: {prompt}"
    
    try:
        resp = requests.post(
            API_URL,
            headers={"x-api-key": API_KEY},
            json={
                "message": full_prompt,
                "profile": "reasoning"
            }
        )
        if resp.status_code != 200:
            return f"Error: {resp.status_code}"
        return resp.json()["reply"]
    except Exception as e:
        return f"Exception: {e}"

def get_memory(query):
    try:
        resp = requests.post(
            MEMORY_URL,
            json={"q": query, "top_k": 3}
        )
        data = resp.json()
        matches = data.get("matches", [])
        return "\n".join([f"- {m['text']}" for m in matches])
    except Exception as e:
        return ""

def run_test():
    # Fact: "LanceRAGTaskCreator creates 3-agent RAG system with Query Planner, Critic and RAG Agent."
    # Question: "What 3 agents does the LanceRAGTaskCreator create?"
    
    question = "What 3 specific agents does the LanceRAGTaskCreator create?"
    print(f"QUESTION: {question}\n")
    
    # 1. Control (No Memory)
    print("--- CONTROL (No Memory) ---")
    start = time.time()
    answer_control = call_engine(question)
    print(f"Answer: {answer_control}")
    print(f"Time: {time.time() - start:.2f}s\n")
    
    # 2. Experimental (With Memory)
    print("--- EXPERIMENTAL (With Memory) ---")
    start = time.time()
    
    # Retrieve
    print("Retrieving context...")
    context = get_memory("LanceRAGTaskCreator")
    print(f"Retrieved:\n{context}\n")
    
    # Ask
    answer_exp = call_engine(question, context)
    print(f"Answer: {answer_exp}")
    print(f"Time: {time.time() - start:.2f}s\n")
    
    # 3. Verdict
    print("--- VERDICT ---")
    if "Query Planner" in answer_exp and "Critic" in answer_exp:
        print("PASS: Memory enabled correct answer.")
    else:
        print("FAIL: Memory did not help (or engine failed).")

if __name__ == "__main__":
    run_test()
