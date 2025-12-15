# BACKGROUND LAUNCH INSTRUCTIONS

> [!CRITICAL]
> The previous terminal session was frozen (Exit Code 130).
> The AI Agent created a background launcher but could not execute it.

## How to Launch Meta6 (Background)

1. Open a **New Terminal**.
2. Run this single command:

```bash
cd /Users/jobs/Desktop/tmp-meta3-engine-test && sh scripts/bg_launch.sh
```

This will:
1. Kill any zombie processes.
2. Launch the **Meta6 Hyper-Kernel** in `nohup` (background) mode.
3. Log output to `logs/hyper.log`.

## Verification
Tail the logs to see the Fluid Kernel initializing:
```bash
tail -f logs/hyper.log
```
