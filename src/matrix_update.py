import json, os
# Inject meta2 semantics into Stark Surface
matrix = json.load(open('docs/matrix.json','r') if os.path.exists('docs/matrix.json') else open('/dev/null','r') or {})
meta2 = json.load(open('docs/meta2-semantics.json','r'))
matrix['meta2_bootstrap'] = meta2
json.dump(matrix, open('docs/matrix.json','w'), indent=2)
print('System Matrix updated with meta2 fractal scaffolding.')