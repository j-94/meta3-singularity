# Ruliad Kernel Slice (demo goal)

This documents the new `ruliad.kernel` goal now exposed by the engine on `http://127.0.0.1:8080/run`.

## What it does
- Generates a multiway graph slice for a tiny string rewrite system.
- Defaults: seed `"01"`; rules `["01"→"10", "10"→"011"]`; depth `8`.
- Emits artifacts: states/edges JSONL, multiway DOT, causal DOT, and a minimal HTML viewer.

## How to run
```bash
curl -s -X POST http://127.0.0.1:8080/run \
  -H 'content-type: application/json' \
  -d '{
    "goal_id":"ruliad.kernel",
    "inputs":{"seed":"01","depth":8},
    "policy":{"gamma_gate":0.5,"time_ms":12000,"max_risk":0.1,"tiny_diff_loc":0}
  }'
```
- Returns a manifest with `deliverables` pointing to the generated files under `runs/ruliad_kernel/<run_id>/`.
- Bits for the sample run: `a=1.0 u=0.1 p=1.0 e=0 d=0 i=0 r=0 t=0.95 m=0`.

## Sample receipt (latest run)
- Run ID: `r-e986463a-fc7b-4418-a5e6-8f49bef5d784`
- Deliverables:
  - `runs/ruliad_kernel/r-0cfdf718-9f78-4485-9e85-9c4f40a5bd2b/states.jsonl`
  - `runs/ruliad_kernel/r-0cfdf718-9f78-4485-9e85-9c4f40a5bd2b/edges.jsonl`
  - `runs/ruliad_kernel/r-0cfdf718-9f78-4485-9e85-9c4f40a5bd2b/multiway.dot`
  - `runs/ruliad_kernel/r-0cfdf718-9f78-4485-9e85-9c4f40a5bd2b/causal.dot`
  - `runs/ruliad_kernel/r-0cfdf718-9f78-4485-9e85-9c4f40a5bd2b/index.html`
- Evidence: `states=13`, `edges=15`, `depth=8`, rules as above, success=true.

## Artifacts published for GitHub
This folder contains a copy of that run's artifacts so the repo can host them directly:
- `states.jsonl`
- `edges.jsonl`
- `multiway.dot`
- `causal.dot`
- `index.html` (loads the DOT text inline)

## Minimal workflow example (CI-friendly)
- Start engine (if not already running): `./start_engine.sh`
- Hit the goal: `curl -s -X POST http://127.0.0.1:8080/run -H 'content-type: application/json' -d '{"goal_id":"ruliad.kernel","inputs":{"seed":"01","depth":6},"policy":{"gamma_gate":0.5,"time_ms":12000,"max_risk":0.1,"tiny_diff_loc":0}}' > /tmp/ruliad_run.json`
- Parse deliverables: `jq -r '.manifest.deliverables[]' /tmp/ruliad_run.json`
- (Optional) Upload `multiway.dot` and `causal.dot` as GitHub Actions artifacts.

## How to view locally
```
open docs/ruliad-kernel/index.html
# or
dot -Tpng docs/ruliad-kernel/multiway.dot -o /tmp/multiway.png
```
