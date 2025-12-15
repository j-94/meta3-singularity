import requests
import json
import time

BASE_URL = "http://localhost:8080"

def test_recursive_agent():
    print(f"\n[TEST] Meta-Loop Recursion...")
    
    # Goal: A multi-step task that won't complete in 1 turn if we were just doing single-shot.
    # The 'recursive_agent_handler' in Rust simulates the loop.
    payload = {
        "goal": "Prepare deployment: 1. Build Docker. 2. Push to Registry. 3. Deploy to Cluster. DONE.",
        "max_turns": 5
    }
    
    try:
        t0 = time.time()
        r = requests.post(f"{BASE_URL}/nstar/recursive", json=payload, timeout=60)
        t1 = time.time()
        
        if r.status_code != 200:
            print(f"❌ FAIL: Status {r.status_code}")
            print(r.text)
            return

        data = r.json()
        print("✅ PASS: Recursion executed.")
        print(f"   Status: {data.get('status')}")
        print(f"   Turns Taken: {data.get('turns', '?')}")
        print(f"   Latency: {(t1-t0):.2f}s")
        print("\n--- History Trace ---")
        print(data.get("history", ""))
        
    except Exception as e:
        print(f"❌ FAIL: Connection Error ({e})")

if __name__ == "__main__":
    test_recursive_agent()
