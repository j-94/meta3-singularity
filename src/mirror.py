#!/usr/bin/env python3
from git import Repo
import json, csv, re, textwrap, datetime as dt

class SemanticExtractor:
    def __init__(self, repo_url:str, rules):
        self.repo_url = repo_url
        self.rules = rules # Lindenmayer driver flags
        self.nodes = {}
    
    def load(self):
        r = Repo.clone_from(self.repo_url, tmp:="/tmp/clone")
        date = dt.datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')
        self.nodes[f"Signal{date}"] = dict(
            files=[n.name for n in r.tree().traverse()],
            commits=[c.hexsha[:8] for c in r.iter_commits(max_count=20)]
        )
        return self
    
    def stylize(self):
        # Minimal self-modifying L-system mirror
        pattern = lambda seed: [s.strip() for s in seed.split(' -> ')][0]
        mirror = {n: pattern(n) for n in self.rules if 'P' in n}
        return json.dumps(mirror, indent=2)
    
    def emit(self):
        return '\n'.join([self.stylize()])

if __name__ == "__main__":
    extractor = SemanticExtractor(
        repo_url="https://github.com/A_int/bookmarks-deepresearch",
        rules=["P -> PL", "L -> P"]
    ).load()
    open("src/mirror.json","w").write(extractor.emit())