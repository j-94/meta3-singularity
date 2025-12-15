import json, datetime
sg = json.load(open('docs/semantic_graph.json'))
matrix = {
    'last_sync': str(datetime.datetime.utcnow()),
    'total_nodes': len(sg),
    'imports': [n['name'] for n in sg if n['type'] in ('FunctionDef', 'ClassDef')],
    'edges': [[sg[i]['name'], sg[j]['name']] for i in range(len(sg)) for j in range(i+1, len(sg)) if any(k in sg[j]['path'] for k in sg[i]['path'])],
    'axioms': list({re.split(r'[\s:]', s['sig'])[2] for s in sg if 'def ' in s['sig'][:50]})[:50]
}
open('src/system_matrix.json', 'w').write(json.dumps(matrix, indent=2))
print('[OK] System Matrix re-carved at src/system_matrix.json')