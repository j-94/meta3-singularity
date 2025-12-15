import subprocess
import json
import base64
import re
import datetime
from pathlib import Path

def gh_command(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout.strip()

def decode_readme(encoded_content):
    return base64.b64decode(encoded_content).decode('utf-8')

def extract_core_purpose(readme):
    # Look for the first meaningful sentence after the title/h1
    lines = readme.split('\n')
    for line in lines:
        line = line.strip('#*- ')
        if line and len(line) > 20 and not line.startswith('!'):
            sentences = re.split(r'[.!?]+', line)
            if sentences[0] and len(sentences[0]) > 15:
                return sentences[0].strip()
    return "Purpose not articulated"

def calculate_fidelity(repo):
    desc_len = len(repo['description'] or '')
    lang_count = len(repo['languages'])
    
    # Recency score (decays exponentially from now)
    updated = datetime.datetime.fromisoformat(repo['updatedAt'].replace('Z', '+00:00'))
    now = datetime.datetime.now(datetime.timezone.utc)
    days_old = max((now - updated).days, 1)
    recency_score = 1 / (1 + days_old / 30)  # 30-day half-life
    
    # Normalized dimensions
    desc_norm = min(desc_len / 200, 1.0)
    lang_norm = min(lang_count / 5, 1.0)
    
    # Deep project indicator: README implies complexity
    return round((desc_norm * 0.3 + lang_norm * 0.2 + recency_score * 0.5), 3)

# Fetch repo data
repos_raw = gh_command("gh repo list j-94 --limit 50 --json name,description,url,updatedAt,languages")
repos = json.loads(repos_raw)[:10]

# Build fidelity matrix
fidelity_data = []
for repo in repos:
    readme_raw = gh_command(f"gh api repos/j-94/{repo['name']}/readme")
    readme_json = json.loads(readme_raw) if readme_raw else {}
    readme_content = decode_readme(readme_json.get('content', ''))
    
    purpose = extract_core_purpose(readme_content)
    fidelity = calculate_fidelity(repo)
    
    fidelity_data.append({
        'name': repo['name'],
        'url': repo['url'],
        'core_purpose': purpose,
        'fidelity_score': fidelity,
        'last_update': repo['updatedAt'][:10]
    })

# Generate markdown table
md_content = "# Repository Fidelity Matrix\n\n"
md_content += "| Project | Purpose | Fidelity Score | Last Updated |\n"
md_content += "|---------|----------|----------------|--------------|\n"

for item in sorted(fidelity_data, key=lambda x: x['fidelity_score'], reverse=True):
    md_content += f"| [{item['name']}]({item['url']}) | {item['core_purpose']} | **{item['fidelity_score']}** | {item['last_update']} |\n"

Path("docs/FIDELITY_MATRIX.md").write_text(md_content)

# Generate JSON for graph analysis
graph_data = {
    'nodes': [
        {
            'id': item['name'],
            'purpose': item['core_purpose'],
            'fidelity': item['fidelity_score'],
            'url': item['url']
        } for item in fidelity_data
    ],
    'metadata': {
        'generated_at': datetime.datetime.utcnow().isoformat() + 'Z'
    }
}

Path("docs/FIDELITY_GRAPH.json").write_text(json.dumps(graph_data, indent=2))

print(f"✓ Analyzed {len(fidelity_data)} repositories")
print(f"✓ Fidelity matrix: docs/FIDELITY_MATRIX.md")
print(f"✓ Graph data: docs/FIDELITY_GRAPH.json")