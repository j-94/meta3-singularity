import ast, json, glob, os, re

# STATIC EXTRACTOR (Length-1 reflections of KGOT semantics)
data = {'nodes': set(), 'rules': [], 'meta': {}}
for pyfile in glob.glob('/tmp/kg_analysis/**/*.py', recursive=True):
    with open(pyfile) as f:
        try:
            tree = ast.parse(f.read())
        except:
            continue
    stack = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and hasattr(node.func, 'attr'):
            if 'Node' in node.func.attr or 'Graph' in node.func.attr:
                data['nodes'].add(pyfile.split('/')[-1])
                stack.append(node.func.attr)
        elif isinstance(node, ast.Assign) and isinstance(node.value, ast.Str):
            m = re.search(r'([A-Z])\s?→\s?([A-Z])', node.value.s)
            if m:
                data['rules'].append([m.group(1), m.group(2)])
# Distill rules for System Matrix
compressed = [[k,v] for k,v in dict(zip(*map(set, zip(*data['rules'])))).items()] or [["K","G"],["G","K"]]
data['meta'] = {"repo": "knowledge-graph-of-thoughts", "ruleCount": len(compressed)}
with open('re/knowledge.json', 'w') as fp:
    json.dump({**data, 'nodes': list(data['nodes'])}, fp, sort_keys=True, indent=2)
print('KG semantics extracted → re/knowledge.json')