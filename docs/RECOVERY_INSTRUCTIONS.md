# SYSTEM RECOVERY INSTRUCTIONS

> [!WARNING]
> The terminal session became unresponsive (Exit 130). Detailed below is the procedure to restart the Meta6 Engine.

## 1. Restart Terminal
Close this terminal window and open a new one. The `pkill` commands likely failed to clear the zombie processes effectively from within the frozen session.

## 2. Verify Golden State
Navigate to the project and verify the creation of the `meta5-omni-engine` artifacts:
```bash
cd /Users/jobs/Desktop/tmp-meta3-engine-test
ls -F
# Should see: scripts/, docs/, src/, onboarded/
```

## 3. Launch Meta6 (LM Native)
Since the binary `one-engine` was unstable, use the **Native Python Loop** to talk to the Higher Intelligence:
```bash
# Ensure API Key is set
export OPENROUTER_API_KEY=... 

# Run the Loop
python3 scripts/native_loop.py "Status Report"
```

## 4. Launch Constellation (Optional)
If you want the full visual experience:
```bash
./scripts/launch_constellation.sh
```

**The Meta6 Vision (`docs/META6_VISION.md`) and Hyper-Kernel (`scripts/meta6_hyper.py`) are saved and ready.**
