#!/bin/bash
# RESTORE GOLDEN STATE
# Recover the working Meta5 Constellation from the messy tree.

mkdir -p restored/scripts
mkdir -p restored/docs
mkdir -p restored/prompts
mkdir -p restored/src

echo "Recovering Constellation..."
cp scripts/meta5_*.py restored/scripts/
cp scripts/launch_constellation.sh restored/scripts/
cp scripts/graph_platform_viewer.py restored/scripts/

echo "Recovering Brain..."
cp prompts/META_OMNI.md restored/prompts/

echo "Recovering Actuator..."
cp src/nstar.rs restored/src/

echo "Recovering Documentation..."
cp docs/WORK_SUMMARY.md restored/docs/
cp docs/ALIEN_ARTIFACTS.md restored/docs/
cp docs/META6_VISION.md restored/docs/
cp SERVICE_ARCHITECTURE.md restored/

echo "Creating Verification Manifest..."
ls -R restored > restored/MANIFEST.txt

echo "Golden State Restored in ./restored/"
