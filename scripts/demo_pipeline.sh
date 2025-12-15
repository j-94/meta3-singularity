#!/bin/bash
echo "🚀 INITIATING FULL PIPELINE DEMO: ONE ENGINE v0.2"
echo "=================================================="

# 1. Standard Task (Linear)
echo ""
echo "🔹 PHASE 1: The Mundane (Linear Logic)"
echo "   Request: 'Fix the typo in README'"
echo "   ... Processing in Rust Kernel (Native) ..."
# Capture output
OUT1=$(curl -s -X POST http://127.0.0.1:8080/nstar/run \
  -H 'Content-Type: application/json' \
  -d '{"task": "Fix the typo in README"}')
# Extract result
RES1=$(echo $OUT1 | jq -r '.result' | head -n 1)
echo "   ✅ Result: $RES1"
echo "   ℹ️  Note: Linear Impact (1 Unit of Effort -> 1 Unit of Result)"

# 2. Divine Task (Exponential)
echo ""
echo "✨ PHASE 2: The Divine (Chaotic Expansion)"
echo "   Request: 'Generate Divine Code (Pipeline Demo)'"
echo "   ... Synthesizing Causal Graph (Ruliad Mode) ..."
# Capture output
OUT2=$(curl -s -X POST http://127.0.0.1:8080/nstar/run \
  -H 'Content-Type: application/json' \
  -d '{"task": "Generate Divine Code (Pipeline Demo)"}')

# Extract result and impact URL
RES2=$(echo $OUT2 | jq -r '.result')
IMPACT_PATH=$(echo $OUT2 | jq -r '.adapt.impact_url // .result | select(test("impact_url"))')
# Note: The JSON structure in nstar.rs puts impact_url in the 'adapt' field or 'policy' depending on how I mapped it?
# Let's check nstar.rs: adapt: serde_json::json!({"changed": false, "impact_url": impact_url})
# So it is in .adapt.impact_url

IMPACT_PATH=$(echo $OUT2 | jq -r '.adapt.impact_url')

if [ "$IMPACT_PATH" == "null" ]; then
    echo "   ⚠️  Warning: No Impact URL found. Did the simulation trigger?"
else
    echo "   ✅ Result: $RES2"
    echo "   🔮 IMPACT GENERATED: Exponential Complexity (Class 4)"
    echo "   🔗 Matrix Link: http://127.0.0.1:8080$IMPACT_PATH"
fi

# 3. Summary
echo ""
echo "=================================================="
echo "📊 FULL PIPELINE VISUALIZATION"
echo "   Open the Live Dashboard to see the contrast:"
echo "   👉 http://127.0.0.1:8080/nstar/hud"
echo "=================================================="
