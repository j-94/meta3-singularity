from ruliad import Kernel
import networkx as nx
import pathlib, json, glob

class SemanticOverlay(Kernel):
    def __init__(self, path='.'):
        super().__init__(mode='real', seed=str(path))
        self.repo_root = pathlib.Path(path)
        self.graph = nx.DiGraph()
        self._index()

    def _index(self):
        for f in self.repo_root.rglob('**/*.py'):
            imports = self._imports(f)
            [self.graph.add_edge(str(f), i) for i in imports]
        run_payload(self.graph, overlay=True)

    def _imports(self, f):
        return [l.split()[1].strip('"\'') for l in f.read_text().splitlines() if l.startswith('import ') or l.startswith('from ')]

overlay = SemanticOverlay('meta-archive-runs')