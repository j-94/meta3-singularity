#!/bin/bash
# Force Background Launch of Meta6 Hyper-Kernel
# Intended to bypass frozen foreground session.

# 1. Nuke everything
echo "Nuking zombies..."
pkill -9 -f one-engine || true
pkill -9 -f python3 || true

# 2. Wait for settle
sleep 2

# 3. Launch Hyper-Kernel in background (nohup)
echo "Launching Meta6 Hyper-Kernel..."
mkdir -p logs
nohup python3 scripts/meta6_hyper.py > logs/hyper.log 2>&1 &
PID=$!

echo "Meta6 is LIVE. PID: $PID"
echo "Check logs/hyper.log for Fluid State."
