import os, json, re, subprocess as s, hashlib as h

ROOT = 'video-slider'
def hash_path(p): return h.md5(str(p).encode()).hexdigest()[:7]

graph = {'nodes':{},'edges':[]}

# Capture semantic tokens
SEM = re.compile(r'\b(fps|scrub|timeline|chunk|blob|webm|mp4|buffer|frame|seek|seekbar)\b')

def scan():
    for dirpath,_,files in os.walk(ROOT):
        for f in files:
            p = os.path.join(dirpath,f)
            if os.path.splitext(f)[1] in {'.js','.ts','.html','.css'}:
                txt = open(p).read()
                node = graph['nodes'][p] = {
                    'type':'js/css/html',
                    'size':len(txt),
                    'sig': SEM.findall(txt.lower()),
                    'hash': hash_path(p)
                }
                if f.endswith('.html'):
                    node['viewport'] = 'slider.pool'
def link_deps():
    for p,n in graph['nodes'].items():
        for sig in n['sig']:
            edge = {'src':n['hash'],'tgt':sig,'label':'uses'}
            graph['edges'].append(edge)
# Emit updated System Matrix chunk
def emit():
    matrix = {
        "system": "video-slider",
        "nodes": graph['nodes'],
        "edges": graph['edges'],
        "mass_attractor":"timeline",
        "freq_harmonics": list({sig for _,n in graph['nodes'].items() for sig in n['sig']})
    }
    print(json.dumps(matrix,indent=2))

scan(); link_deps(); emit()