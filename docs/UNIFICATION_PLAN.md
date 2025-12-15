# UNIFICATION PLAN — Meta3 Omni Engine
Canonical sources: GOLDEN_MANIFEST v1.0, current directory *ls*.

## 0. Decree
Only files listed in *assets={core_kernel, configuration}* belong. All else are noise and must vanish.

## 1. Noise Audit List (DELETE)
| Artifact | Rationale | Safe Command |
|----------|-----------|--------------|
| `meta6_hyper.py` | Legacy runtime shim, obsoleted by Rust kernel | `rm meta6_hyper.py` |
| `.DS_Store` (os-x) | OS detritus | `find . -name '.DS_*' -delete` |
| `output.log` / `debug.json` / `tmp.*` | Ephemeral runtime logs | `rm -f output.log debug.json tmp.*` |
| `__pycache__/` | Python cache sprawl | `find . -type d -name __pycache__ -exec rm -rf {} +` |
| `node_modules/` | Stray npm droppings | `rm -rf node_modules package-lock.json` |
| `.env`, `.vscode/`, `.idea/` / `*.swp` | Editor/workspace junk | `rm -rf .env* .vscode/ .idea/ *.swp` |

> These have zero counterparts in GOLDEN_MANIFEST and thus fall under entropy.

## 2. Signal Validation (KEEP)
| Asset | GOLDEN Path | Validation Rule |
|-------|-------------|-----------------|
| Rust kernel prototype | `src/nstar.rs src/api.rs src/main.rs src/lib.rs` | `cargo check` must exit 0; no empty `fn main()`. |
| Hyper-Graph config | `hyper_graph.yaml` | YAML well-formed, includes `engine_version`, `graph_nodes` `.root`. |
| Build manifest | `Cargo.toml` | `[package.name] == "meta3-omni"`, edition 2021, deps w/o conflicts (lockfile Psalm clean). |
| Launcher | `start_engine.sh` | Executable bit, shebang `#!/usr/bin/env bash`, calls `cargo run --release`. |

## 3. Execution Order (Idempotent)
```sh
# 3.1 Sanitize
git clean -Xdf          # fast wipe of every git-ignored file
git checkout HEAD .      # reset tracked noise
# 3.2 Verify
cargo check && echo "✓ Rust health"
bash -n start_engine.sh && echo "✓ Launcher syntax"
# 3.3 Commit checkpoint
git add -A && git commit -m "chore: post-unification ground truth"
```

## 4. Rollback Strategy
Tag pre-purge: `git tag before_unification`.
Restore if `-Deleted noise was secretly required` via rebase/recover.

-End of plan-