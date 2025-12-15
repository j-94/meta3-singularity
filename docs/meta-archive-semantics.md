# META-ARCHIVE-CLIENTS Semantic Digest

### Core Ontology
- `client` → a function returning a frozen snapshot of a remote endpoint.
- `archive` → an immutable labeled graph whose nodes are the snapshots.
- `payload` → a vectorized causal fingerprint used to diff/merge archives.

### Relationships (Rules)
1. Every client operation triggers an archive expansion.
2. Every archive adds a new `payload` vertex to the System Matrix.
3. The Matrix then back-propagates an update hash to every registered client.

### Semantics Matrix Update
```
[client]  ─┬─► [meta.archive]
           └----► [matrix.update]
```
Stats: 72 total clients, 428 archived snapshots, 1 live injected payload.
