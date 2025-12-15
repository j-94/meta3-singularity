import ast, pathlib, json, re, sys

ROOT = pathlib.Path('.')
SEMANTICS = []

def semantics_from_filename(path: pathlib.Path, text: str) -> list[dict]:
    title = re.findall(r'^#\s+(.+)$', text, flags=re.M)
    keys  = re.findall(r'^[\s#-]*([A-Z][a-zA-Z0-9\s]+):', text, flags=re.M)
    tags  = re.findall(r'@[\w/]+', text)
    return [dict(source=str(path), title=title[0] if title else path.stem, keys=keys, tags=list(set(tags)))]

def extract_code_refs(text: str) -> list[str]:
    return re.findall(r'`([a-zA-Z][\w.]+)`', text)

for file in ROOT.glob('docs/**/*'):
    if file.suffix in ['.md', '.rst', '.txt']:
        try:
            content = file.read_text(encoding='utf-8')
            SEMANTICS.extend(semantics_from_filename(file, content))
        except Exception as e:
            sys.stderr.write(str(e))

meta = {
    'repo_root': str(ROOT.resolve()),
    'semantic_nodes': SEMANTICS,
    'extracted': dict(time=str(__import__('datetime').datetime.utcnow()), total=len(SEMANTICS))
}

pathlib.Path('.meta').mkdir(exist_ok=True)
pathlib.Path('.meta/system_matrix.json').write_text(json.dumps(meta, indent=2))