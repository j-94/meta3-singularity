from itertools import product

# Fractal Semantic Extractor
class ApplyAI_Matrix:
    eigenvectors = {
        'theories': lambda f: any(x in str(f) for x in ['neural', 'transformer', 'rl']),
        'tests': lambda f: 'test_' in str(f) or 'assert' in str(f),
        'applied': lambda f: 'apply' in str(f).lower() or 'use' in str(f),
        'ai': lambda f: 'model' in str(f) or 'train' in str(f)
    }
    
    def probe(self, path):
        import os, ast
        nodes = []
        for root, _, files in os.walk(path):
            for f in files:
                if f.endswith('.py'):
                    full = os.path.join(root, f)
                    with open(full) as fh:
                        try:
                            tree = ast.parse(fh.read())
                            for node in ast.walk(tree):
                                semantics = {k: v(node) for k,v in self.eigenvectors.items() if v(f)}
                                if any(semantics.values()):
                                    nodes.append({'file':full, 'node':ast.dump(node), 'type':'semantics', **semantics})
                        except:
                            pass
        return nodes
        
    def synthesize(self, data, depth=4):
        from collections import Counter
        patterns = [tuple(d[k] for k in self.eigenvectors) for d in data]
        return dict(Counter(patterns).most_common()[:depth])