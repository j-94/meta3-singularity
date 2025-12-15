import ast, gast, textwrap, inspect
from typing import Any, Dict, List

class Meta²SemanticExtractor:
    """Extracts semantic kernels from self-modifying code"""
    
    def __init__(self, repo_path: str):
        self.repo_path = repo_path
        self.seeds = []
        
    def fractal_parse(self, code: str) -> List[Dict[str, Any]]:
        """Parse code into fractal semantic vectors"""
        tree = gast.parse(code)
        vectors = []
        
        def walk_node(node, depth=0):
            sem = {
                'type': node.__class__.__name__,
                'depth': depth,
                'meta': {},
                'primes': []  # Prime pattern signatures
            }
            
            if hasattr(node, 'body') and isinstance(node.body, list):
                sem['meta']['recursive_nodes'] = sum(
                    1 for n in node.body 
                    if n.__class__.__name__ == node.__class__.__name__
                )
            
            vectors.append(sem)
            
            for child in gast.iter_child_nodes(node):
                walk_node(child, depth + 1)
                
        walk_node(tree)
        return vectors
    
    def extract_bootstrap_kernel(self):
        """Extract the core self-improvement loop"""
        with open(f"{self.repo_path}/boot/genesis.py") as f:
            genesis = f.read()
            
        vectors = self.fractal_parse(genesis)
        
        # Extract recursive patterns
        recursive_seeds = [v for v in vectors if v['meta'].get('recursive_nodes', 0) > 0]
        
        return {
            'seed_patterns': recursive_seeds,
            'meta_kernel': any(v['type'] == 'Lambda' for v in vectors),
            'improvement_cycles': max([v['depth'] for v in vectors], default=0)
        }
        
    def update_system_matrix(self, base_matrix: Dict) -> Dict:
        """Inject meta² semantics into System Matrix"""
        kernel = self.extract_bootstrap_kernel()
        
        return {
            **base_matrix,
            'meta2': {
                'seeds': kernel['seed_patterns'],
                'cycles': kernel['improvement_cycles'],
                'is_fractal': kernel['meta_kernel'],
                'timestamp': int(__import__('time').time())
            }
        }

# Live extraction
if __name__ == "__main__":
    extractor = Meta²SemanticExtractor("../meta2-self-bootstrap-demo")
    matrix = extractor.update_system_matrix({
        'ruliad': {'depth': 0, 'mode': 'collective'},
        'OMNI': {'state': 'bootstrapping'}
    })
    print(matrix)