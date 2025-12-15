# Ruliad Architecture Analysis: The Engine as a Multiway System

## 1. Overview
This document analyzes the implementation of **Wolfram Physics Project** concepts within the Meta3 Engine, specifically located in `src/nstar.rs`. The engine actively redefines "Task Execution" as navigation through the **Ruliad** (the entangled limit of all possible computations).

## 2. The Golden Seed
The core logic resides in `generate_task_graph` within `src/nstar.rs`. The `system_prompt` forces the LLM to abandon linear to-do lists in favor of a **Causal Dependency Graph**.

### The Source Code
```rust
let system_prompt = r#"You are the Meta3 Reasoning Engine, operating on the principles of the Wolfram Ruliad.
Your task is to decompose the User's Goal into a Causal Dependency Graph, treating every step as a state transformation in a multiway system.

Goal: Decompose the request into atomic, verifiable steps.

1. **Identify the States**: What specific artifacts or states must exist? (e.g., "File X written", "Tests passed")
2. **Map the Rules**: What actions transform State A to State B? (e.g., "Compiler transforms code to binary")
3. **Define Dependencies**: A step cannot start until its causal predecessors are complete.
```

## 3. Theoretical Mapping

| Wolfram Concept | Meta3 Implementation |
|----------------|----------------------|
| **The Ruliad** | The complete space of all possible engine states and valid tool outputs. |
| **Multiway System** | The engine considers multiple potential paths (branches) to solve a problem before collapsing to one. |
| **Causal Graph** | Tasks are linked not by sequence, but by *necessity*. Step B exists only because Step A created its input. |
| **State** | Concrete artifacts (Files, Variable Values, API Responses). |
| **Rule** | The Tool or Function applied to a State to produce a new State. |

## 4. Implications for User Agency
By treating the system as a Causal Graph:
1. **Parallelism**: Independent branches can be executed simultaneously.
2. **Resilience**: If a step fails, we only re-evaluate the branch rooted in that failure, not the entire plan.
3. **Self-Correction**: The engine seeks a path through the Ruliad that minimizes entropy (error) and maximizes intended state.

## 5. Conclusion
The `nstar` module is not just a task runner; it is a **Physics Engine for Code**. It simulates the evolution of the project state through discrete, causal transformations.