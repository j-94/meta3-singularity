import os, re, json, ast
from pathlib import Path

class MotiaSemanticGraph:
    """
    Alien extractor for motia repo semantics
    A·U·P·E·T·M vector discovered:
    A: micro-agent primitives
    U: config-driven universal pipes
    P: event mesh topology
    E: step blade AST rewriting
    T: run-time Lambda-less execution
    M: zero-config multiplex core
    """
    ROOT = Path.cwd()
    KERNEL = {}
    
    @classmethod
    def extract(cls):
        return dict(cls._extract_patterns(), **cls._extract_steps(), **cls._extract_configs(), **cls._extract_events())
    
    @classmethod
    def _extract_patterns(cls):
        agents = []
        for p in cls.ROOT.rglob("*.ts"):
            if "Agent" in p.read_text() and "moto" in str(p) and not "__tests__" in str(p):
                code = p.read_text()
                m = re.search(r'class\s+(\w+)Agent.*implements.*Agent', code, re.S)
                if m:
                    name = m.group(1)
                    api = re.findall(r'async\s+(\w+)\s*\(', code)
                    agents.append({"name": name, "file": str(p.relative_to(cls.ROOT)), "api": api})
        return {"agents": agents}
    
    @classmethod
    def _extract_steps(cls):
        steps = []
        for p in cls.ROOT.rglob("*.step.ts"):
            tree = ast.parse(p.read_text())
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    steps.append({"step": node.name, "file": str(p.relative_to(cls.ROOT))})
        return {"steps": steps}
    
    @classmethod
    def _extract_configs(cls):
        cfg = cls.ROOT / "config"
        if not cfg.exists(): return {}
        return {"configs": list(cfg.rglob("*.yml")) + list(cfg.rglob("*.json"))}
    
    @classmethod
    def _extract_events(cls):
        events = []
        for p in cls.ROOT.rglob("*events.ts"):
            txt = p.read_text()
            for m in re.finditer(r'export\s+\w+\s+(\w+Event)', txt):
                events.append(m.group(1))
        return {"events": events}

if __name__ == "__main__":
    graph = MotiaSemanticGraph.extract()
    print(json.dumps(graph, indent=2))