# meta2-auto-dev — System Matrix

Generated recursive trace of this very repo.

## Languages
- javascript (91.1%)
- typescript (8.3%)
- shell (0.5%)
- markdown (0.1%)

## Topics
- a (g)
- a (u)
- d (e)
- g (u)
- r (e)

## Semantic Dependency Graph

### `AgentLoop` (`src/core/agent-loop.js`)
`omni`, `recursive`, `kernel_spawn`\n\n### `Guardrails` (`src/guardrails/index.js`)
`policy_engine`, `eval_fence`, `censor`\n\n### `MergeService` (`src/git/merge-service.ts`)
`cryptography`, `conflict_resolver`, `webhook`\n\n```
{
  "total_files": 86,
  "total_lines": 5407,
  "code_complexity": {
    "cyclomatic_avg": 9.4,
    "depth_max": 18
  },
  "dependencies": {
    "direct": [
      "ws@^8",
      "diff3@^0",
      "yaml@^2"
    ],
    "dev": [
      "husky",
      "prettier",
      "eslint"
    ]
  }
}
```
