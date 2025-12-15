import json
import os
from collections import Counter

UTIR_FILE = "/Users/jobs/Desktop/runs/utir/unified_utir.jsonl"

def analyze_payloads():
    print(f"Deep diving into payloads in {UTIR_FILE}...")
    
    events = []
    with open(UTIR_FILE) as f:
        for line in f:
            try:
                events.append(json.loads(line))
            except:
                pass
                
    receipts = [e for e in events if e.get("type") == "RECEIPT"]
    print(f"Found {len(receipts)} receipts.")
    
    # 1. Analyze "text" field structure
    # Many seem to be JSON strings
    parsed_payloads = []
    raw_texts = []
    
    for r in receipts:
        text = r.get("text", "")
        if not text:
            continue
            
        try:
            payload = json.loads(text)
            if isinstance(payload, dict):
                parsed_payloads.append(payload)
            else:
                raw_texts.append(text)
        except:
            raw_texts.append(text)
            
    print(f"\n--- Structured Payloads ({len(parsed_payloads)}) ---")
    # Aggregate keys
    all_keys = Counter()
    for p in parsed_payloads:
        all_keys.update(p.keys())
        
    for k, v in all_keys.most_common():
        print(f"Key '{k}': {v} occurrences")
        # Show a few unique values for this key
        values = set()
        for p in parsed_payloads:
            if k in p:
                val = str(p[k])
                values.add(val)
        print(f"  Examples: {list(values)[:3]}")

    print(f"\n--- Raw Text Payloads ({len(raw_texts)}) ---")
    text_counter = Counter(raw_texts)
    for t, c in text_counter.most_common(10):
        print(f"({c}) {t}")

if __name__ == "__main__":
    analyze_payloads()
