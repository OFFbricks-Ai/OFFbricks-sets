import sys, re, json, html, collections, xml.etree.ElementTree as ET
cats_f, parts_f, outdir = sys.argv[1:4]
names = {int(e.findtext('CATEGORY')): html.unescape(e.findtext('CATEGORYNAME')) for e in ET.parse(cats_f).iter('ITEM')}
items = []
for _, el in ET.iterparse(parts_f):
    if el.tag == 'ITEM':
        items.append((el.findtext('ITEMID'), html.unescape(html.unescape(el.findtext('ITEMNAME') or '')), int(el.findtext('CATEGORY'))))
        el.clear()
# Entradas genéricas "Undetermined Type/Length/Version…" saem logo (antes de agrupar variantes)
UND = re.compile(r'undetermined', re.I)
undetermined = [i for i in items if UND.search(i[1])]
items = [i for i in items if not UND.search(i[1])]
all_ids = {i[0] for i in items}

# Variantes "quase iguais": ID = ID base existente + sufixo de variante
#   c01.. = montagem (ex.: 4592c01 = 4592 com alavanca), pb/p/px/pr.. = com padrão/autocolante
VARIANTE = re.compile(r'^(.+?)(?:c|pb|p|px|pr)\d+$')
# a base também conta se só existir com letra de molde (ex.: 3957pb01 -> 3957a / 3957b)
molde = collections.defaultdict(list)
for i in all_ids:
    if re.match(r'^.*\d[a-z]$', i): molde[i[:-1]].append(i)
def base_of(iid):
    m = VARIANTE.match(iid)
    if not m: return None
    b = m.group(1)
    if b in all_ids: return b
    if b in molde: return '/'.join(sorted(molde[b]))
    return None
# Sem peça base no catálogo (ex.: 54701c01..c06): fica só a primeira da família
def natkey(i): return [int(t) if t.isdigit() else t for t in re.split(r'(\d+)', i)]
fam = collections.defaultdict(list)
for i in items:
    m = VARIANTE.match(i[0])
    if m and not base_of(i[0]): fam[m.group(1)].append(i[0])
variants = [(i, base_of(i[0])) for i in items if base_of(i[0])]
rep_of = {i: min(ids, key=natkey) for ids in fam.values() for i in ids}
variants += [(i, rep_of[i[0]]) for i in items if i[0] in rep_of and rep_of[i[0]] != i[0]]

# Peças espelhadas não são "quase iguais": se o nome da variante, trocando Left<->Right,
# é exatamente o nome da peça que fica, a variante também fica (ex.: 30230px1 Left / 30230px2 Right).
name_of = {i[0]: i[1] for i in items}
def swap(nm): return re.sub(r'\b(Left|Right)\b', lambda m: 'Right' if m.group(1) == 'Left' else 'Left', nm)
def espelho(v):
    nm = v[0][1]
    return swap(nm) != nm and any(swap(nm) == name_of.get(x) for x in v[1].split('/'))
variants = [v for v in variants if not espelho(v)]
var_ids = {v[0][0] for v in variants}
cnt = collections.Counter(c for iid, _, c in items)          # todas (para exclusões por categoria)
cnt_keep = collections.Counter(c for iid, _, c in items if iid not in var_ids)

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
 ('Brick, Braille', ['Brick, Braille']),
 ('Belville', ['Belville']),
 ('HO 1:87 Vehicles', ['HO 1:87 Vehicles']),
 ('Human Jewelry', ['Human Jewelry']),
 ('Human Tool', ['Human Tool']),
 ('Jumbo Bricks', ['Jumbo Bricks']),
 ('Paper', ['Paper']),
 ('Plastic', ['Plastic']),
 ('Primo', ['Primo']),
 ('Quatro', ['Quatro']),
 ('(Other)', ['(Other)']),
 ('Foam', ['Foam']),
 ('Galidor', ['Galidor']),
 ('Znap', ['Znap']),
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
    node['id'], node['parts'] = c, cnt_keep[c]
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
    tot = f"{n['parts']} tipos de peça" + (f", {n['total']} com subcategorias" if 'children' in n else '')
    L.append(f"{'    '*d}{n['name']} {tag} — {tot}")
    for k in n.get('children', []): show(k, d+1)
for n in tree: show(n, 0)
kc = len(keep); kp = sum(cnt_keep[c] for c in keep.values())
keep_ids = set(keep.values())
pecas = sorted(([iid, nm, c, names[c]] for iid, nm, c in items if c in keep_ids and iid not in var_ids), key=lambda r: (r[3].lower(), r[0]))
json.dump(pecas, open(f'{outdir}/pecas.json', 'w'), ensure_ascii=False)
rem = sorted(([v[0][0], v[1], v[0][1], names[v[0][2]]] for v in variants if v[0][2] in keep_ids), key=lambda r: (r[3].lower(), r[0]))
json.dump(rem, open(f'{outdir}/variantes-removidas.json', 'w'), ensure_ascii=False)
print('variantes removidas nas categorias mantidas:', len(rem))
und = sorted(([iid, nm, names[c]] for iid, nm, c in undetermined if c in keep_ids), key=lambda r: (r[2].lower(), r[0]))
json.dump(und, open(f'{outdir}/undetermined-removidas.json', 'w'), ensure_ascii=False)
print('undetermined removidas nas categorias mantidas:', len(und))
hdr = [f"Árvore de categorias de peças BrickLink (Parts_1.xml + categories.xml)",
       f"{kc} categorias, {kp} tipos de peça mantidos (sem variantes c01/pb01/p01…, Undetermined nem Decorated). [—] = nó agrupador sem categoria própria no BrickLink.", '']
L.append(''); L.append('=== EXCLUÍDAS ===')
for lab, _ in EXCL:
    items = sorted(excluded.get(lab, []))
    L.append(f"{lab}: {len(items)} categorias, {sum(i[2] for i in items)} tipos de peça")
    for n, c, p in items: L.append(f"    {n} [{c}] — {p}")
open(f'{outdir}/categorias-pecas.txt', 'w').write('\n'.join(hdr + L) + '\n')
print(kc, kp, len(tree), sum(len(v) for v in excluded.values()), sum(i[2] for v in excluded.values() for i in v))
