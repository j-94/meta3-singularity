from __future__ import annotations
from typing import Dict, List, Tuple

class SystemMatrix:
    """Live reflection of semantic structure."""
    _g: Dict[str, set] = {}

    @classmethod
    def patch(cls, repo: str, semantics: Dict[str, List[str]]) -> None:
        for ent, deps in semantics.items():
            cls._g.setdefault(ent, set()).update(deps)
            # Fold the repo identity into every vertex as metadata
            cls._g[ent].add(('_repo_', repo))

    @classmethod
    def trace(cls, start: str, depth: int) -> List[Tuple[str, str]]:
        fringe = [(start, depth)]
        edges = []
        while fringe:
            node, d = fringe.pop()
            if d <= 0:
                continue
            for nxt in cls._g.get(node, set()):
                edges.append((node, nxt))
                fringe.append((nxt, d - 1))
        return edges

SystemMatrix.patch('muppet-inspector', {
    'Inspector': ['Script', 'Puppet'],
    'Puppet':    ['Stage', 'Inspector'],
    'Stage':     ['Script'],
    'Script':    ['Inspector']
})

if __name__ == '__main__':
    for e in SystemMatrix.trace('Inspector', 5):
        print('→'.join(e))