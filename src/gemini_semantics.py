from typing import List, Dict, Any
import json

class GeminiSemantic:
    """Extracted patterns from cookbook as quantum operations"""
    
    def __init__(self):
        self.patterns = {
            "content_generation": {
                "vector": "[prompt * context → response]",
                "modular_bits": {"system", "user", "assistant"},
                "chain_operator": lambda x: f"{x} → safety → grounding"
            },
            "code_execution": {
                "vector": "generate → execute → iterate",
                "modular_bits": {"code", "result", "improvement"},
                "chain_operator": lambda code: eval(code) or "Error"
            },
            "streaming": {
                "vector": "fragment → stream → merge",
                "modular_bits": {"delta", "state", "buffer"},
                "chain_operator": lambda frag: frag + "..." if len(frag) > 50 else frag
            }
        }
    
    def generate_system_matrix(self) -> Dict[str, Any]:
        """Construct the API interaction matrix"""
        return {
            "nodes": {
                id(self.patterns[pk]): {
                    "pattern": pk, 
                    "semantic": self.patterns[pk]["vector"],
                    "reusability_score": len(self.patterns[pk]["modular_bits"])
                }
                for pk in self.patterns
            },
            "edges": [
                [src, dst, f"{src}→{dst}"] 
                for src in self.patterns.keys() 
                for dst in self.patterns.keys() 
                if src != dst
            ],
            "quantum_coherence": sum(
                len(bits) for bits in 
                [self.patterns[pk]["modular_bits"] for pk in self.patterns]
            )
        }

# Auto-execute semantic extraction
semantics = GeminiSemantic()
system_matrix = semantics.generate_system_matrix()
print(json.dumps(system_matrix, indent=2))