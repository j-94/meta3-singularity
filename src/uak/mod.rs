use wasm_bridge::{WasmNode, CausalTx};
use once_cell::sync::Lazy;

static KERNEL: Lazy<WasmNode> = Lazy::new(|| WasmNode::spawn("rust.kernel.wasm"));
static GATEWAY: Lazy<WasmNode> = Lazy::new(|| WasmNode::spawn("ts.gateway.wasm"));

pub fn merge() -> CausalTx {
    KERNEL.bind(&GATEWAY).causal_tx("ruliad.agent")
}