# AGI Single-Turn System — Ruliad-Based Architecture

## The Core Insight

Traditional LLM agents:
```
User → LLM → Tool → LLM → Tool → LLM → ... → Answer
       ↑_____ multiple turns, expensive, brittle _____↑
```

Ruliad AGI:
```
User → [State₀] → Apply Rules → [Multiway Graph of All States] → Find Optimal Path → Answer
                               ONE computation
```

## The Abstraction Mapping

| AGI Concept | Ruliad Equivalent |
|-------------|-------------------|
| User Goal | Seed state (initial configuration) |
| Agent Capabilities | Rewrite rules `(pattern → replacement)` |
| Possible Actions | State transitions (edges in multiway graph) |
| Execution Trace | Path through the graph |
| Final Answer | Terminal state matching goal predicate |

## State Representation

The "state" is NOT a string — it's a **Hypergraph of Facts**:

```rust
struct WorldState {
    facts: HashSet<Fact>,   // ("file_exists", "/tmp/foo.py")
    goals: HashSet<Goal>,   // ("user_wants", "auth_system")
    resources: HashMap<String, Value>, // context, budget, etc.
}
```

## Capabilities as Rewrite Rules

Instead of `"01" → "10"`, we have:

```rust
// Capability: Write File
Rule {
    pattern: Fact("goal", "create_file", path),
    replacement: [
        Fact("file_exists", path),
        Fact("goal_satisfied", "create_file", path)
    ],
    preconditions: [Fact("has_permission", "write", dir(path))],
    effects: ["FileSystem.Write"],
}

// Capability: Execute Code
Rule {
    pattern: Fact("goal", "run_script", path),
    replacement: [
        Fact("executed", path),
        Fact("output", path, "$RESULT")
    ],
    preconditions: [Fact("file_exists", path)],
    effects: ["LangRuntime.Execute"],
}
```

## The AGI Loop (Single Turn)

```rust
fn agi_solve(user_input: &str) -> Solution {
    // 1. Parse user input into initial state
    let state_0 = parse_to_hypergraph(user_input);
    
    // 2. Load all available rules (capabilities)
    let rules = load_capability_rules();
    
    // 3. Generate multiway graph up to depth limit
    let graph = generate_multiway(state_0, rules, depth=10);
    
    // 4. Find states that satisfy the goal predicate
    let terminal_states = graph.filter(|s| s.satisfies_goal());
    
    // 5. Find optimal path (shortest, cheapest, safest)
    let best_path = dijkstra(graph, state_0, terminal_states, cost_fn);
    
    // 6. Extract the sequence of capabilities to execute
    let plan: Vec<Capability> = best_path.edges().map(|e| e.rule.effect);
    
    // 7. Return the plan (or execute it directly)
    Solution { plan, final_state: best_path.end() }
}
```

## Why This Is Better

| Problem with Multi-Turn LLM | Ruliad Solution |
|----------------------------|-----------------|
| LLM can hallucinate next step | Rules are formally verified |
| Context window limits | Graph is computed, not remembered |
| Each turn has latency/cost | One computation, deterministic |
| No backtracking | Multiway explores ALL paths |
| Greedy (local optima) | Graph search finds global optimum |

## The "Optimal Path" Problem

Finding the best path through the Ruliad is:
- **A* Search** if we have a heuristic (distance to goal)
- **Dijkstra** if we have costs (time, tokens, risk)
- **BFS** if we want shortest path (fewest steps)
- **Monte Carlo Tree Search** if we want to sample

## Example: "Create an auth system"

```
State₀: { goal("create", "auth_system"), context("rust_project") }

Rule "plan_architecture":
  goal("create", X) → subgoals(["design_schema", "implement_backend", ...])

Rule "design_schema":
  subgoal("design_schema") + context("rust") → file("src/schema.rs", code)

Rule "implement_backend":
  subgoal("implement_backend") + file("src/schema.rs") → file("src/auth.rs", code)

... multiway graph explores all orderings, finds optimal ...

Optimal Path:
  State₀ → plan_architecture → design_schema → implement_backend → run_tests → DONE
```

## Implementation Outline

```rust
// In nstar.rs or new module

pub struct AgiKernel {
    rules: Vec<RewriteRule>,
    max_depth: usize,
    cost_fn: fn(&Edge) -> f64,
}

impl AgiKernel {
    pub fn solve(&self, user_input: &str) -> Result<AgiSolution> {
        let state_0 = self.parse_input(user_input)?;
        let graph = self.generate_multiway(state_0)?;
        let goal_states = self.find_goal_states(&graph);
        let path = self.find_optimal_path(&graph, &goal_states)?;
        let plan = self.extract_plan(&path);
        Ok(AgiSolution { path, plan, graph })
    }
}
```

## Next Steps

1. **Define the Fact/State schema** (what entities exist in the world)
2. **Convert capabilities to formal rules** (preconditions, effects)
3. **Implement graph search** (A*, Dijkstra, or MCTS)
4. **Add goal predicate evaluation** (when is a state "terminal"?)
5. **Wire to real executors** (actually run FileSystem.Write, etc.)

---

*The Ruliad is not a metaphor. It's a computational model.*
