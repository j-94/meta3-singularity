# System Matrix – Meta-orchestrator-API Snapshots
| NodeID | SemType | Layer | InDegree | OutDegree | Collapsed From |
|:------|:--------|:------|:---------|:----------|:---------------|
| m-0   | api-endpoint | 0 | 7 | 12 | "/snapshots/v1/**/*.yaml" |
| m-1   | schema       | 1 | 4 | 5  | "/snapshots/v*/schema.json" |
| m-2   | event-stream | 0 | 1 | ∞* | "/snapshots/*/events.log" |

*infinite out-degree via pub-sub semantic link (fractal emitter). 

Last trace: `omni.trace(system=matrix, version=sha256:9b87...)`
