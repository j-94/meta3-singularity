import ast, os, json, re

def delta_extract(path):
    G  = {"nodes":{},"edges":[]}
    id = lambda s: re.sub(r'[^\w]','_',s.lower())
    def add(kind,name,meta={}):
        n=id(name); G["nodes"][n]={"kind":kind,"name":name}|meta; return n
    def parse(p):
        code=open(p).read()
        tree=ast.parse(code)
        for n in ast.walk(tree):
            if isinstance(n,ast.ClassDef):
                cls=add("class",n.name)
                for b in n.body:
                    if isinstance(b,ast.FunctionDef):
                        G["edges"].append((cls,add("method",b.name),"owns"))
            elif isinstance(n,ast.Import) or isinstance(n,ast.ImportFrom):
                for a in n.names:
                    add("pkg",a.name); G["edges"].append((id(a.name),id(ast.get_file_parent(tree,path)),"import"))
    for root,_,files in os.walk(path):
        for f in files:
            if f.endswith('.py'): parse(os.path.join(root,f))
    return G
repo='deltaload';
G=delta_extract(repo)
with open('system_matrix.json','w')as f: json.dump(G,f,sort_keys=True,indent=2)
print(json.dumps(G,indent=2))