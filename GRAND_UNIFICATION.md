# The Grand Unification: Meta3 Recursive Empire

## The Vision
We move from a "collection of scripts" to a **Recursive Empire**. The codebase is not a static set of files, but a living **Organism** with distinct Organs (Capabilities) that interact via a standard protocol.

## The Organization (Org-Chart)

### 1. The Core (High-Frequency Trading)
*   **Role**: Execution, Visualization, Physics, State Management.
*   **Tech**: **Rust** (`src/`, `one-engine`).
*   **Mandate**: Speed, Safety, Truth. 
*   **Output**: The `System Matrix` (Graph), The `Pulse` (Server).

### 2. The Cortex (Deep Thinking)
*   **Role**: Analysis, Pattern Recognition, Strategy, Self-Reflection (MVK).
*   **Tech**: **Python** (`scripts/`).
*   **Mandate**: Insight, Flexibility, Learning.
*   **Output**: `Decision Artifacts` (Markdown), `Canon` (Patterns).

### 3. The Surface (Tangible Interface)
*   **Role**: Interaction, Observation, Command.
*   **Tech**: **HTML/JS** (`ui/`).
*   **Mandate**: Usability, Beauty, Minimum Friction.
*   **Output**: User Intents.

### 4. The Memory (Immutable Ledger)
*   **Role**: History, Audit, Context.
*   **Tech**: **JSON-L** (`trace/receipts.jsonl`), **Markdown** (`runs/`).
*   **Mandate**: Permanence, Searchability.
*   **Output**: The "Truth".

## The Workflow: "The Loop"

We no longer run "scripts". We invoke **Intents** via the **Grand Unifier (`meta3`)**.

1.  **User**: `meta3 evolve` (Intent)
2.  **Core**: Rust Engine receives intent.
3.  **Cortex**: Engine spawns Python "Analyst" to review state.
4.  **Core**: Engine executes Analyst's plan.
5.  **Surface**: Graph updates in real-time.
6.  **Memory**: Ledger records the cycle.

## Immediate Action Plan

1.  **Unify the CLI**: Create `meta3` (a shell wrapper) that routes all commands.
2.  **Define the Brain**: `META_MANIFEST.yaml` maps intents to scripts/binaries.
3.  **Bridge the Gap**: Update `nstar.rs` to execute *any* capability defined in the manifest (System-as-Tool).
4.  **Self-Improvement**: Running `meta3 optimize` runs MVK on the repo itself.

---
*Status: Architecture Defined. Proceeding to Implementation.*
