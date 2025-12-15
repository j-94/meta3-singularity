# Meta3 Singularity: The Grand Unification

This repository represents the unification of the Meta3 System (One Engine), merging the Rust Execution Kernel with the Neuro-Symbolic Task Planner.

## Architecture

- **Core**: Rust-based `one-engine` (formerly `nstar`).
- **Brain**: Neuro-Symbolic Planner (LLM-backed Causal Graphs).
- **Interface**: HTTP + SSE for real-time artifact streaming.

## The Grand Unification Plan

The system has self-architected its own evolution. See the generated plan in `runs/task_graphs/`.

### Migration Streams
1. **Mechanism Consolidation**: Merging `meta5` and `meta2` runtimes.
2. **Component Rehost**: Unifying UI panels.
3. **Runtime Config Sync**: Dynamic `field` integration.

## Usage

```bash
# Start the Engine
cargo run --bin one-engine

# Trigger the Planner
curl -X POST http://localhost:8080/nstar/run -d '{"task": "Plan my next feature"}'
```
 
