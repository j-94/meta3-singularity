#!/bin/bash
# HARD RESET SCRIPT
# Run this if the system is stuck giving Exit Code 130 or hanging.

echo "🛑 KILLING ALL BACKGROUND PROCESSES..."

# 1. Kill Engine
pkill -9 -f one-engine
pkill -9 -f meta3-engine
pkill -9 -f meta5-omni

# 2. Kill Python
pkill -9 -f python3
pkill -9 -f python

# 3. Kill Cargo/Rust
pkill -9 -f cargo
pkill -9 -f rustc

# 4. Remove Locks
rm -f .oneengine/one-engine.pid
rm -f engine_pid
rm -f .git/index.lock

echo "✅ System process table cleaned."
echo "🧹 Cleaning temporary build artifacts (optional)..."
# rm -rf target/

echo "🔄 Ready. Try running './start_engine.sh' again."
