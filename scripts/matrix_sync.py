import json, pathlib
from ruliad_bindings import kernel_seed

sem = json.loads(pathlib.Path('reports/semantics.json').read_text())
rules = [[k,v['type']] for k,v in sem.items()]
kernel_seed('semantics_sync', 'simulated', rules=rules, depth=8)