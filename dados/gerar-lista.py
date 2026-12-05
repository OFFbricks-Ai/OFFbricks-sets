# Lista completa: categoria -> subcategoria -> tipos de peça (HTML com secções que abrem/fecham + texto)
import sys, json, html, os, re
d = sys.argv[1]
tree = json.load(open(os.path.join(d, 'categorias-pecas.json')))
by = {}
for iid, nm, cid, cn in json.load(open(os.path.join(d, 'pecas.json'))): by.setdefault(cid, []).append((iid, nm))
nk = lambda i: [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', i)]
T, H = [], []
def walk(n, depth):
    pecas = sorted(by.get(n['id'], []), key=lambda p: nk(p[0])) if n['id'] else []
    lab = f"{n['name']} ({n['total']})"
    T.append('    ' * depth + ('# ' if depth == 0 else '> ') + lab)
    for iid, nm in pecas: T.append('    ' * (depth + 1) + f"{iid}  {nm}")
    H.append(f'<details{" open" if depth else ""}><summary>{html.escape(lab)}</summary><div class="in">')
    if pecas:
        H.append('<table>' + ''.join(f'<tr><td class="id">{html.escape(i)}</td><td>{html.escape(m)}</td></tr>' for i, m in pecas) + '</table>')
    for k in n.get('children', []): walk(k, depth + 1)
    H.append('</div></details>')
for n in tree: walk(n, 0)
total = sum(n['total'] for n in tree)
open(os.path.join(d, 'lista-completa.txt'), 'w').write(f"Lista completa: {len(tree)} categorias de topo, {total} tipos de peça\n\n" + '\n'.join(T) + '\n')
open(os.path.join(d, 'lista-completa.html'), 'w').write(f"""<!DOCTYPE html><html lang="pt"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><title>Categorias e tipos de peça</title>
<style>body{{font:14px system-ui,sans-serif;margin:16px;max-width:1000px}}summary{{cursor:pointer;padding:3px 0;font-weight:600}}
.in{{margin-left:18px}}table{{border-collapse:collapse;margin:2px 0 8px}}td{{padding:1px 8px;border-bottom:1px solid #eee;vertical-align:top}}
.id{{font-family:ui-monospace,monospace;white-space:nowrap;color:#1F4E78}}input{{padding:6px;width:100%;max-width:400px;margin:8px 0}}</style></head><body>
<h2>Categorias e tipos de peça</h2><p>{len(tree)} categorias de topo · {total} tipos de peça. Clique numa categoria para a abrir.</p>
<input id="q" placeholder="Procurar ID ou nome…" oninput="f(this.value)">
<div id="t">{''.join(H)}</div>
<script>function f(q){{q=q.toLowerCase();document.querySelectorAll('#t tr').forEach(r=>r.style.display=!q||r.textContent.toLowerCase().includes(q)?'':'none');
document.querySelectorAll('#t details').forEach(e=>{{if(q)e.open=[...e.querySelectorAll('tr')].some(r=>r.style.display!=='none')}})}}</script></body></html>""")
print(len(T), total)
