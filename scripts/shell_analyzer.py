import os,re,json
from pathlib import Path

shell_paths = [os.path.expanduser(p) for p in ['~/.bash_history','~/.zsh_history','~/.fish_history']]
patterns = {
    'directory_navigation': r'cd\s+([^;\n]+)',
    'package_management': r'(npm|pip|cargo|brew)\s+(install|add|remove)',
    'git_workflow': r'git\s+(checkout|merge|rebase|stash|commit)',
    'tool_usage': r'(python3?|node|go|rustc|docker)\s+([^;\n]+)'
}
semantics = {k: [] for k in patterns}
for path in shell_paths:
    if Path(path).exists():
        with open(path) as f:
            hist = f.read()
            for key, regex in patterns.items():
                semantics[key].extend(re.findall(regex, hist))
with open('reports/shell_semantics.json','w') as f:
    json.dump({k: list(set(v))[-50:] for k,v in semantics.items()}, f, indent=2)