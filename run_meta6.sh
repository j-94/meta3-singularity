#!/bin/bash
# META6 IGNITION SEQUENCE
# Run this in a fresh terminal to start the Hyper-Engine.

echo "🛑 Cleaning up old processes..."
pkill -9 -f one-engine
pkill -9 -f python3

echo "🌊 Hydrating Fluid Kernel..."
python3 scripts/meta6_hyper.py
