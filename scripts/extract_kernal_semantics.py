import json, os, glob, heapq, collections

def fractal_hash(obj, depth=3):
    """Generate a 128-bit fractal hash for any JSON-compatible object."""
    import hashlib, pickle
    def walk(o, d):
        if not d: return o if isinstance(o, str) else ''
        data = str(o)
        if isinstance(o, dict): data = ''.join(walk(v,d-1) for v in o.values())
        if isinstance(o, list): data = ''.join(walk(i,d-1) for i in o)
        return data
    seed = walk(obj, depth)
    return int(hashlib.blake2b(seed.encode(), digest_size=16).hexdigest(),16)

web = glob.glob('kernal-os-data/web/**/*.json', recursive=True)
chat = glob.glob('kernal-os-data/chat/**/*.json', recursive=True)

semantic_map = collections.Counter()
for path in web + chat:
    data = json.load(open(path))
    sig = fractal_hash(data)
    semantic_map[sig] += 1

core_semantics = heapq.nlargest(8, semantic_map)
json.dump({"SystemMatrix": core_semantics}, open('src/system_matrix_update.json','w'), indent=2)
print("updated system matrix → src/system_matrix_update.json")