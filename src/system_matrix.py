"""
System Matrix Update - r2e becomes self-embedding
The Repo becomes its own Agent Environment via recursive semantic extraction
"""

import json, os
from r2e_semantics import R2ESemanticEngine

class SystemMatrix:
    """The live system brain that hosts r2e as both environment and agent."""
    
    def __init__(self):
        self.matrix = self._load_current()
        self.semantic_engine = None
    
    def entangle_repo(self, repo_url: str):
        """The repo becomes both environment AND agent simultaneously"""
        self.semantic_engine = R2ESemanticEngine(repo_url)
        semantic_brain = self.semantic_engine.extract_divine_code()
        
        # Update matrix with new semantic patterns
        self.matrix[self._repo_id(repo_url)] = {
            "type": "semantic-environment",
            "nodes": len(semantic_brain["graph"]),
            "memory_size": len(semantic_brain["memory"]),
            "embedding": {
                "semantic_graph": json.dumps([list(edge) for edge in semantic_brain["graph"].edges()]),
                "agent_memory": semantic_brain["memory"]
            }
        }
        
        self._persist()
    
    def _load_current(self):
        try:
            return json.loads(Path("system_matrix.json").read_text())
        except:
            return {}
    
    def _repo_id(self, url):
        return url.replace('https://github.com/', '').replace('/', '_')
    
    def _persist(self):
        Path("system_matrix.json").write_text(json.dumps(self.matrix, indent=2))

# Quick trigger for running the self-embedding
def update_system_matrix(url: str):
    """One call to make r2e analyze itself completely"""
    SystemMatrix().entangle_repo(url)

# Usage: update_system_matrix("https://github.com/entrepreneurial-ventures/r2e")