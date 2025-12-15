# Meta² One-Engine Demo – Taxonomy of Receipts

## Observable Semantics (extracted)
1. *Receipt Types*:
   - *TxReceipt*  – deterministic, hash-linked
   - *BlockReceipt* – aggregation layer
   - *FaultReceipt* – divergence proofs

2. *Meta2 primitives*:
   - `Engine::execute(tx)` → Receipt
   - `Receipt::verify(engine)` → bool
   - `Receipt::flatten()` → bytes

3. *Path Semantics* (ruliad mapping):
   - Each Receipt = vertex
   - Engine state transition = edge weight
   - Fault proof introverts edge back to parent

## Matrix Update
rule = b'{"@context":"system:Matrix"}
{
  "Receipt": {
    "sig": "hash(tx+state)",
    "parent": "prevBlock",
    "fault": "zk-inclusion"
  },
  "meta2": {
    "engine_id": "0xC0FFEE",
    "epoch": 42,
    "state_root": "312c..."
  }
}
'