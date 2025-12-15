# src/meta3/system_matrix.py
from __future__ import annotations
from typing import Dict, List
from .kernel import KernelNode, Vector, Context

class SystemMatrix(KernelNode):
    sig: Vector[int]           # 8-node core signature
    entropy_gradient: Vector[float]  # dE/dτ (chrono-fractal)

    # auto-extracted semantics (Omni scan @ 2024-06-25)
    semantic_map: Dict[str, List[str]] = {
        "KernelAgent": ["/src/core/agent.py", "/src/llm/kernels.py", "/src/ui/mvs.py"],
        "monologue_expando": ["/src/ui/stark.py", "/src/ui/mvs.py"],
        "stark_shell_exec": ["/src/shell/shim.py", "/src/ui/stark.py"],
        "omni_layer": ["/src/shell/shim.py", "/OMNI_channel"],
    }

    def evolve(self, ctx: Context) -> "SystemMatrix":
        # --- Semantic Ω-integration point ---
        for sym, refs in self.semantic_map.items():
            ctx.anchor(sym, refs)
        return self.proto(ctx)