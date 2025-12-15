# Meta² Idea Validator – Autonomous Slice Notes

This report captures the automation assets added for the GrokCode-4 "Idea Validator" persona. Run everything from the repo root unless noted.

## New Automation Assets

- `automation/idea_validator_plan.yaml` spells out the PlanSpec tasks, guardrails, and success signals for the slice.
- `automation/idea_validator_autobuild.py` drives the sequence (orchestrator → MCP servers → prompt bake → runtime config). It creates per-process logs under `automation/.logs/` and state in `automation/.state/`.
- `automation/templates/idea_validator_prompt.txt` feeds the prompt baker; the resulting YAML lands at `prompts/idea-validator-v0.yaml`.
- `automation/idea_validator_runtime.yaml` (generated) records running PIDs, smoke results, and outstanding manual steps after each run.

## Usage

```bash
python automation/idea_validator_autobuild.py \
  [--whatsapp-path /path/to/whatsapp-mcp] \
  [--interactive] \
  [--no-launch] \
  [--force-prompt]
```

What happens:
1. Checks `http://127.0.0.1:8080/healthz`; launches uvicorn if it is not healthy (unless `--no-launch`).
2. Starts Meta² and Apple MCP servers; logs go to `automation/.logs/meta2_mcp.log` and `automation/.logs/apple_mcp.log`.
3. Locates the WhatsApp MCP repo (defaults to `./whatsapp-mcp`, otherwise prompts). If it cannot pair, it records a manual action and keeps going.
4. Bakes the GrokCode-4 persona prompt with `meta2-engine prompts bake` and stores the YAML.
5. Emits `automation/idea_validator_runtime.yaml` and prints a summary of manual follow-ups (WhatsApp QR scan, osascript permissions, etc.).

## Manual Follow-ups

- WhatsApp pairing still needs a human to scan the QR or provide session tokens; watch the log mentioned in the summary. Use `--interactive` if you want the script to prompt for the repo path inline.
- Apple automation may request Accessibility permissions when `osascript` runs. Approve the dialog and rerun the script if tool calls fail.
- Populate any required API keys (`ORCH_API_KEY`, WhatsApp credentials) in your shell or `.env` before re-running for a full autonomous loop.
- Before enabling live reminder scheduling, confirm the persona output and approve the workflow.

Once the outstanding actions are closed, rerun `automation/idea_validator_autobuild.py` to refresh the runtime config and ensure the stack is green.
