# Meta3 Singularity: The Grand Unification

This repository represents the unification of the Meta3 System (One Engine), merging the Rust Execution Kernel with the Neuro-Symbolic Task Planner.

## Architecture

- **Core**: Rust-based  (formerly ).
- **Brain**: Neuro-Symbolic Planner (LLM-backed Causal Graphs).
- **Interface**: HTTP + SSE for real-time artifact streaming.

## The Grand Unification Plan

The system has self-architected its own evolution. See the generated plan in .

### Migration Streams
1. **Mechanism Consolidation**: Merging  and  runtimes.
2. **Component Rehost**: Unifying UI panels.
3. **Runtime Config Sync**: Dynamic  integration.

## Running

```bash
cargo run --bin one-engine
curl -X POST http://localhost:8080/nstar/run -d '{"task": "Plan world domination"}'
```

