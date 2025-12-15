#!/bin/bash
# loop_debug.sh: Simple CLI Debugger for N* Engine
# Usage: ./loop_debug.sh "Your task here"

TASK="${1:-Ping system}"
ENGINE="http://127.0.0.1:8080"
RECEIPTS_FILE="trace/receipts.jsonl"

echo "🔄 [Loop] Submitting Task: \"$TASK\""
echo "----------------------------------------"

# 1. Trigger Run & Capture JSON
RESPONSE=$(curl -s -X POST -H 'Content-Type: application/json' "$ENGINE/nstar/run" -d "{\"task\":\"$TASK\"}")

# 2. Extract Fields for Display
RESULT=$(echo $RESPONSE | jq -r '.result')
OK=$(echo $RESPONSE | jq -r '.ok')

if [ "$OK" == "true" ]; then
    STATUS="✅ PASS"
else
    STATUS="❌ FAIL"
fi

echo "$STATUS | Result: $RESULT"
echo "----------------------------------------"

# 3. Show Last 3 Receipts from Disk (The Source of Truth)
echo "📜 Recent Receipts (Tail):"
if [ -f "$RECEIPTS_FILE" ]; then
    tail -n 3 "$RECEIPTS_FILE" | while read -r line; do
        # Extract fields using jq for clean formatting
        RUN_ID=$(echo "$line" | jq -r '.run_id')
        TASK_NAME=$(echo "$line" | jq -r '.task')
        COST=$(echo "$line" | jq -r '.cost')
        
        # Check success status in the receipt line
        REC_OK=$(echo "$line" | jq -r '.ok')
        if [ "$REC_OK" == "true" ]; then ICON="✅"; else ICON="❌"; fi
        
        printf "   [%s] %s | Cost: $%.4f | Task: %s\n" "$RUN_ID" "$ICON" "$COST" "$TASK_NAME"
    done
else
    echo "   (No receipts found at $RECEIPTS_FILE)"
fi

echo ""
echo "✨ Task Complete."
echo "📊 Live Dashboard: http://127.0.0.1:8080/nstar/hud"
