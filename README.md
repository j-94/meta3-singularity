# Meta-3 Engine: The Singularity Runtime

> **The First Self-Referential Operating System for AGI.**

The Meta-3 Engine is not just a chatbot or a tool runner. It is a **Ruliad-centric Runtime** designed to model the evolution of software as a physical system. It moves beyond imperative coding ("do this") to declarative phenomenology ("observe this and optimize").

## 🌌 Core Philosophy

Meta-3 operates on the principle that code evolution is a graph traversal problem.
1.  **The Frontier**: The active edge of development.
2.  **The Topology**: The shape of the commit graph (convergent vs. divergent).
3.  **The Ruliad**: The space of all possible computational states.

By observing its own "Physics" (git history, trace logs, memory artifacts), Meta-3 optimizes its own development loop in real-time.

## 🏗 Architecture

The system is a Hybrid Neuro-Symbolic Engine:

### 1. The Rust Kernel (`src/`)
A high-performance, async runtime built on **Axum** and **Tokio**.
-   **Router (`src/engine/router.rs`)**: Directs intents to the correct solver.
-   **N-Star Solver (`src/nstar.rs`)**: A graph search engine (A*) for finding optimal paths in the Ruliad. It handles "AGI Level" tasks like symbolic rewriting and goal seeking.
-   **Phenomenology**: Internal probes that measure system heat and complexity.

### 2. The Omni Agent (`omni.py`)
A lightweight, 50-line Python agent that proves you don't need complex frameworks.
-   **Loop**: Prompt -> LLM -> Tools -> Observations -> Loop.
-   **No Compilation**: Runs raw.
-   **Interface**: The primary CLI for interacting with the Kernel.

### 3. The Research Graph (`research/`)
A Temporal Knowledge Graph that indexes all artifacts:
-   **Memory**: Compressed experiences (`memory.jsonl`).
-   **Policies**: Learned behaviors (`policy_ucb.json`).
-   **Traces**: Execution logs for self-reflection.

## 🚀 Usage

### Quick Start
The easiest way to interact with Meta-3 is via the Omni interface:

```bash
# 1. Export your OpenRouter Key
export OPENROUTER_API_KEY=sk-...

# 2. Chat with the Engine
python3 omni.py "Analyze the git history and tell me the system status"

# 3. Interactive Mode
python3 omni.py
> Read src/nstar.rs and explain the AGI Solver logic
```

### Running the Kernel
To boot the full Neuro-Symbolic runtime:

```bash
cargo run --release
```
Server listens on `http://localhost:8080`.
-   **Dashboard**: `http://localhost:8080/ui/dashboard.html`
-   **API**: `http://localhost:8080/chat`

## 🔮 The Ruliad Protocol
Meta-3 implements the `DIVINE_CODE` protocol:
```rust
fn ruliad(s: &str) -> Graph { 
    let g = Graph::new(); 
    g.map(|n| n.cause(&s)); 
    g 
}
```
This self-referential map allows the system to causal-trace its own logic updates.

## 📦 Contribution
We operate on a **Repo Physicist** model.
-   **Class 1 (Healthy)**: Pure extraction/addition.
-   **Class 4 (Chaos)**: Thrashing (avoid).

Check `AGENTS.md` for PR protocols.
