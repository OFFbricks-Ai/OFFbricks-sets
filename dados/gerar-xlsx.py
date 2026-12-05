import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
tree = json.load(open(sys.argv[1]))
wb = Workbook(); ws = wb.active; ws.title = 'Árvore'
hdr = ['Nível 1', 'Nível 2', 'Nível 3', 'Nível 4', 'Nome completo BrickLink', 'ID', 'Tipos de peça', 'Total c/ subcategorias']
ws.append(hdr)
fills = ['DDEBF7', 'F2F2F2', None, None]
def add(n, d):
    row = [''] * 4; row[d] = n['name']
    ws.append(row + [n['path'], n['id'] or '—', n['parts'], n['total']])
    r = ws.max_row
    if d == 0:
        for c in ws[r]: c.font = Font(bold=True); c.fill = PatternFill('solid', fgColor=fills[0])
    for k in n.get('children', []): add(k, d + 1)
for n in tree: add(n, 0)
for c in ws[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='1F4E78')
for col, w in zip('ABCDEFGH', [22, 20, 16, 14, 40, 8, 10, 22]): ws.column_dimensions[col].width = w
ws.freeze_panes = 'A2'; ws.auto_filter.ref = ws.dimensions
r = ws.max_row + 2
ws.cell(r, 1, 'TOTAL').font = Font(bold=True)
ws.cell(r, 7, f'=SUM(G2:G{r-2})').font = Font(bold=True)
import os
d = os.path.dirname(os.path.abspath(sys.argv[1]))
for title, fn, cols, widths in [
    ('Tipos de peça', 'pecas.json', ['ID', 'Nome', 'Cat. ID', 'Categoria'], [14, 90, 8, 30]),
    ('Variantes removidas', 'variantes-removidas.json', ['ID removido', 'Fica a peça', 'Nome', 'Categoria'], [16, 16, 90, 30]),
    ('Undetermined removidas', 'undetermined-removidas.json', ['ID removido', 'Nome', 'Categoria'], [16, 90, 30])]:
    w = wb.create_sheet(title); w.append(cols)
    for r in json.load(open(os.path.join(d, fn))): w.append(r)
    for c in w[1]: c.font = Font(bold=True, color='FFFFFF'); c.fill = PatternFill('solid', fgColor='1F4E78')
    for col, wd in zip('ABCD', widths): w.column_dimensions[col].width = wd
    w.freeze_panes = 'A2'; w.auto_filter.ref = w.dimensions
wb.save(sys.argv[2])
