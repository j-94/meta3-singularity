# State of the Union: Rust-First Hierarchy

1. **The One Engine (Rust)** is the sole kernel.
2. Python artifacts in `scripts/` are strictly clients/adapters.
3. Root directory noise has been unified into `_trash/`.
4. **Active Kernel**: `src/nstar.rs` (Universal Actuator).