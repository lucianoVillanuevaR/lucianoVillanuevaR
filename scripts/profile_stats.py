import json
import os
from pathlib import Path
from collections import Counter
from urllib.request import Request, urlopen
from xml.sax.saxutils import escape

USER = "lucianoVillanuevaR"

def api(path):
    req = Request("https://api.github.com" + path, headers={
        "Authorization": "Bearer " + os.environ["GH_TOKEN"],
        "Accept": "application/vnd.github+json",
        "User-Agent": "profile-stats"
    })
    with urlopen(req, timeout=30) as response:
        return json.load(response)

repos = []
page = 1
while True:
    batch = api(f"/users/{USER}/repos?per_page=100&page={page}")
    repos.extend(batch)
    if len(batch) < 100:
        break
    page += 1
owned = [r for r in repos if not r["fork"]]
langs = Counter()
for repo in owned:
    langs.update(api(f"/repos/{USER}/{repo['name']}/languages"))
total = sum(langs.values())
profile = api(f"/users/{USER}")
metrics = [("Repositorios públicos", profile["public_repos"]),
           ("Estrellas recibidas (sin forks)", sum(r["stargazers_count"] for r in owned)),
           ("Seguidores", profile["followers"])]
parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="680" height="220" viewBox="0 0 680 220">',
'<rect width="680" height="220" rx="12" fill="#0d1117" stroke="#30363d"/>',
'<g font-family="Arial,sans-serif" font-size="14" fill="#c9d1d9">',
'<text x="22" y="32" font-size="17" font-weight="bold" fill="#7ee787">Actividad pública</text>',
'<text x="355" y="32" font-size="17" font-weight="bold" fill="#7ee787">Lenguajes principales</text>',
'<path d="M330 20V200" stroke="#30363d"/>']
for i, (label, value) in enumerate(metrics):
    y = 75 + i * 48
    parts.append(f'<text x="22" y="{y}">{label}</text><text x="300" y="{y}" text-anchor="end" font-weight="bold" fill="#f0f6fc">{value}</text>')
colors = ["#3178c6", "#e3b341", "#3fb950", "#a371f7", "#f78166"]
for i, (lang, count) in enumerate(langs.most_common(5)):
    y = 65 + i * 29
    pct = count / total * 100
    parts.append(f'<text x="355" y="{y}">{escape(lang)}</text><text x="655" y="{y}" text-anchor="end">{pct:.1f}%</text><rect x="355" y="{y+5}" width="300" height="4" rx="2" fill="#21262d"/><rect x="355" y="{y+5}" width="{3*pct:.2f}" height="4" rx="2" fill="{colors[i]}"/>')
parts.append('</g></svg>')
path = Path("assets/profile-stats.svg")
path.parent.mkdir(exist_ok=True)
path.write_text("".join(parts), encoding="utf-8")
