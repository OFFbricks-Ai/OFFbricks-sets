import sys, json, html, collections, xml.etree.ElementTree as ET
cats_f, parts_f, outdir = sys.argv[1:4]
names = {int(e.findtext('CATEGORY')): html.unescape(e.findtext('CATEGORYNAME')) for e in ET.parse(cats_f).iter('ITEM')}
cnt = collections.Counter()
for _, el in ET.iterparse(parts_f):
    if el.tag == 'ITEM': cnt[int(el.findtext('CATEGORY'))] += 1; el.clear()

# Exclusões: (rótulo pedido, prefixos de nome; um prefixo apanha a categoria e tudo o que está por baixo)
EXCL = [
 ('DUPLO', ['DUPLO']),
 ('Minifigures', ['Minifigure']),
 ('Micro Doll e Mini Doll', ['Micro Doll', 'Mini Doll']),
 ('Minitalia, Fabuland, Scala e Modulex', ['Minitalia', 'Fabuland', 'Scala', 'Modulex']),
 ('Cardboard Sleeve(s)', ['Cardboard Sleeve']),
 ('Promotional Bricks', ['Brick, Promotional', 'Tile, Promotional']),
 ('Homemaker', ['Homemaker']), ('Track System', ['Track System']),
 ('Soft Bricks', ['Soft Bricks']), ('Sticker Sheet', ['Sticker Sheet']),
 ('Stickered Assembly', ['Stickered Assembly']),
 ('Decorated (todas as categorias decoradas)', []),
]
def excl(n):
    if any(x.strip() in ('Decorated', 'Decor.') for x in n.split(',')) and not any(n == p or n.startswith(p + ',') for _, ps in EXCL for p in ps):
        return 'Decorated (todas as categorias decoradas)'
    for lab, ps in EXCL:
        for p in ps:
            if n == p or n.startswith(p + ','): return lab
excluded = collections.defaultdict(list)
keep = {}
for c in cnt:
    n = names[c]; lab = excl(n)
    (excluded[lab].append((n, c, cnt[c])) if lab else keep.__setitem__(n, c))

def segs(n): return [s.strip() for s in n.split(',')]
root = {'children': {}}
for n, c in keep.items():
    node, path = root, []
    for s in segs(n):
        path.append(s)
        node = node['children'].setdefault(s, {'name': s, 'path': ', '.join(path), 'id': None, 'parts': 0, 'children': {}})
    node['id'], node['parts'] = c, cnt[c]
def fin(node):
    kids = [fin(k) for k in sorted(node['children'].values(), key=lambda k: k['name'].lower())]
    out = {'id': node['id'], 'name': node['name'], 'path': node['path'], 'parts': node['parts'],
           'total': node['parts'] + sum(k['total'] for k in kids)}
    if kids: out['children'] = kids
    return out
tree = [fin(k) for k in sorted(root['children'].values(), key=lambda k: k['name'].lower())]
json.dump(tree, open(f'{outdir}/categorias-pecas.json', 'w'), ensure_ascii=False, indent=1)

L = []
def show(n, d):
    tag = f"[{n['id']}]" if n['id'] else '[—]'
    tot = f"{n['parts']} peças" + (f", {n['total']} com subcategorias" if 'children' in n else '')
    L.append(f"{'    '*d}{n['name']} {tag} — {tot}")
    for k in n.get('children', []): show(k, d+1)
for n in tree: show(n, 0)
kc = len(keep); kp = sum(cnt[c] for c in keep.values())
hdr = [f"Árvore de categorias de peças BrickLink (Parts_1.xml + categories.xml)",
       f"{kc} categorias, {kp} peças mantidas. [—] = nó agrupador sem categoria própria no BrickLink.", '']
L.append(''); L.append('=== EXCLUÍDAS ===')
for lab, _ in EXCL:
    items = sorted(excluded.get(lab, []))
    L.append(f"{lab}: {len(items)} categorias, {sum(i[2] for i in items)} peças")
    for n, c, p in items: L.append(f"    {n} [{c}] — {p}")
open(f'{outdir}/categorias-pecas.txt', 'w').write('\n'.join(hdr + L) + '\n')
print(kc, kp, len(tree), sum(len(v) for v in excluded.values()), sum(i[2] for v in excluded.values() for i in v))
