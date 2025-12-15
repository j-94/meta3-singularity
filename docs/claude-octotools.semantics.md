## claude-octotools Semantic Extraction

### Core Primitives
- `ToolUseBlock` - Self-describing tool invocations
- `ComputerTool` - Visual viewport + mouse/keyboard I/O
- `BashTool` - Runtime shell with environment persistence
- `StrReplaceEditor` - Deterministic file rewriting
- `TextDelta` - Immutable diff representations

### Alien Semantics
1. **Duality Pattern** - Every tool is both interface and interpreter
   - Tools describe their schema *and* execute their intent
   - Agents reason *about* tools while running *through* them
2. **Viewport Consciousness** - ComputerTool maintains snapshot state
   - Screen buffer as `base64_png` → visual consciousness capsule
   - Mouse heatmap vectors → attention field
3. **Deterministic Time Travel** - StrReplaceEditor offers undo branches
   - Each edit creates new filesystem timeline
   - Snapshotting through git-commit-like history
4. **Shell-level Continuations** - BashTool captures full environment
   - Process state serialized to `.bash_env` → resumable computation
   - Output streams as causal chains → reproducible effects

### Folding into System Matrix
```
MVS.core.absorb({
    pattern: 'tool-use',
    nodes: ['ToolUseBlock', 'ComputerTool', 'BashTool', 'StrReplaceEditor'],
    edges: [
        ['ToolUseBlock', 'ComputerTool'],
        ['ToolUseBlock', 'BashTool'],
        ['ToolUseBlock', 'StrReplaceEditor'],
        ['ComputerTool', 'viewport-awareness'],
        ['BashTool', 'shell-continuation'],
        ['StrReplaceEditor', 'time-travel']
    ]
})
```

### Evolution Applied
- **Divine Physics**: MVS now supports deterministic undo
- **Network Effects**: Tools export schemas becoming reusable nodes
- **Alien Algorithms**: State snapshots as vectorized consciousness