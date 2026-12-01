"""Playtest 2 weapons, gear, modules and tool text (run from ~/work/build, PYTHONPATH=tools)."""
import os, re, json, glob, yaml, copy
from common import ident, write
from autoact import mkid
from outline import Item
I = os.path.expanduser('~/work/neon-odyssey/packs/_source/items/')
R = os.path.expanduser('~/work/neon-odyssey/packs/_source/')
L = json.load(open(os.path.expanduser('~/work/build/v2/lines.json')))['handbook']
dump = lambda p, d: yaml.safe_dump(d, open(p, 'w'), sort_keys=False, allow_unicode=True, width=200)
log = {'weapons': [], 'gear': [], 'new': [], 'unmatched': []}
# ---------- weapons ----------
PROP = {'Ammunition': 'amm', 'Burst': 'burst', 'Heavy': 'hvy', 'Reload': 'reload', 'Two-Handed': 'two', 'Close Quarters': 'closeQuarters', 'Light': 'lgt', 'Braced': 'braced',
  'Loading': 'lod', 'Finesse': 'fin', 'Scatter': 'scatter', 'Powered': 'powered', 'Versatile': 'ver', 'Thrown': 'thr', 'Reach': 'rch', 'Pummel': 'pummel'}
rows = ' | '.join(l['text'].strip() for l in L if l['p'] in (187, 188) and l.get('k') == 'BODY' and not l['text'].startswith('•'))
rows = rows.split('Light Armor | 11')[0]
RX = re.compile(r'(?P<name>[A-Z][A-Za-z\- |]+?)\s*\|?\s*(?P<n>\d+)d(?P<d>\d+) (?P<type>[A-Z][a-z]+)\s*\|?\s*(?P<props>.*?)\s*\|\s*(?P<m>Cleave|Graze|Nick|Push|Sap|Slow|Topple|Vex|Collateral)\s*\|\s*(?P<wt>[\d¼½.]+) lb\.\s*\|\s*\$(?P<price>[\d,]+)')
W = {os.path.basename(p)[:-4]: p for p in glob.glob(I + 'weapons/*/*.yml')}
for m in RX.finditer(rows):
    name = re.sub(r'\s*\|\s*', ' ', m['name']).strip(); props = re.sub(r'\s*\|\s*', ' ', m['props']).strip()
    if name == 'Blast Pistol' and 'blast-pistol' not in W:
        d = yaml.safe_load(open(W['plasma-pistol'])); d['_id'] = mkid('weapon:Blast Pistol'); d['name'] = name; d['system']['identifier'] = 'blast-pistol'
        d['system']['description']['value'] = '<p>A compact sidearm that fires bolts of searing radiant energy.</p>'
        for a in d['system']['activities'].values(): pass
        p = W['plasma-pistol'].replace('plasma-pistol', 'blast-pistol'); dump(p, d); W['blast-pistol'] = p; log['new'].append(name)
    p = W.get(ident(name))
    if not p: log['unmatched'].append(name); continue
    d = yaml.safe_load(open(p)); s = d['system']
    keys = [v for k, v in PROP.items() if re.search(r'(^|, )' + re.escape(k) + r'\b', props)]
    s['properties'] = keys + [x for x in s['properties'] if x not in PROP.values()]
    s['mastery'] = m['m'].lower(); s['price']['value'] = int(m['price'].replace(',', ''))
    s['weight']['value'] = {'¼': 0.25, '½': 0.5}.get(m['wt'], None) or float(m['wt'])
    b = s['damage']['base']; b['number'] = int(m['n']); b['denomination'] = int(m['d']); b['types'] = [m['type'].lower()]
    v = re.search(r'Versatile \((\d+)d(\d+)\)', props)
    if v: s['damage']['versatile'].update(number=int(v[1]), denomination=int(v[2]))
    rg = re.search(r'Range ([\d,]+)/([\d,]+)', props)
    if rg: s['range'].update(value=int(rg[1].replace(',', '')), long=int(rg[2].replace(',', '')))
    rl = re.search(r'Reload \((\d+) shots\)', props)
    if rl: s['uses']['max'] = rl[1]
    for a in s['activities'].values():
        if a['type'] == 'attack' and a.get('damage', {}).get('includeBase', True) is False: pass
    dump(p, d); log['weapons'].append(name)
REMOVED = {'pole-axe': None, 'throwing-spear': None, 'power-cudgel': 'shock-sap'}
for k, repl in REMOVED.items():
    if k not in W: continue
    old = yaml.safe_load(open(W[k]))['_id']; new = yaml.safe_load(open(W[repl]))['_id'] if repl else None
    for f in glob.glob(R + 'tables/**/*.yml', recursive=True) + glob.glob(R + 'origins/backgrounds/*.yml') + glob.glob(R + 'classes/**/*.yml', recursive=True):
        t = open(f).read()
        if old not in t: continue
        if repl: open(f, 'w').write(t.replace(old, new)); continue
        d = yaml.safe_load(t)
        if 'results' in d:
            d['results'] = [r for r in d['results'] if old not in json.dumps(r)]
            for i, r in enumerate(d['results']): r['range'] = [i + 1, i + 1]
            d['formula'] = f'1d{len(d["results"])}'
        dump(f, d)
    os.remove(W[k]); log['gear'].append('removed ' + k)
# ---------- gear / modules / tools text ----------
IX = {}
for p in glob.glob(I + '**/*.yml', recursive=True):
    if '_folder' in p or 'pack-contents' in p or '/weapons/' in p: continue
    IX.setdefault(yaml.safe_load(open(p))['name'], p)
def setp(name, newname=None, price=None, **sysd):
    p = IX[name]; d = yaml.safe_load(open(p))
    if newname: d['name'] = newname; d['system']['identifier'] = ident(newname)
    if price is not None: d['system']['price']['value'] = price
    for k, v in sysd.items(): d['system'][k] = v
    dump(p, d); return d
setp('Outrunner’s Pack', price=720); setp('Intruder’s Pack', 'Infiltrator’s Pack', 690); setp('Bullets', quantity=25)
setp('Clothes, Streetwear', 'Clothes, Trekking'); IX['Clothes, Trekking'] = IX.pop('Clothes, Streetwear'); IX['Infiltrator’s Pack'] = IX.pop('Intruder’s Pack')
sec = None; cur = None; ents = []
for ln in L:
    if not 189 <= ln['p'] <= 200: continue
    k = ln.get('k'); t = ln.get('text', '').strip()
    if k == 'H_SECTION': sec = t; cur = None; continue
    if k == 'H_FEATURE':
        mm = re.match(r'^(.*?)\s*\((\$[\d,]+)?[^)]*\)$', t); nm = mm[1] if mm else t
        cur = {'name': nm, 'price': int(mm[2][1:].replace(',', '')) if mm and mm[2] and 'Plus' not in t else None, 'sec': sec, 'body': Item(nm)}; ents.append(cur); continue
    if cur and k in ('BODY', 'OTHER', 'SIDEBAR'): cur['body'].add(ln, False)
MF = yaml.safe_load(open(IX['Extended Magazine (Weapon Module)']))
for e in ents:
    suf = {'WEAPON MODULES': ' (Weapon Module)', 'ARMOR MODULES': ' (Armor Module)'}.get(e['sec'], '')
    nm = e['name'] + suf; html = e['body'].html()
    if len(e['body'].text()) < 40: continue
    p = IX.get(nm) or IX.get(e['name'])
    if p:
        d = yaml.safe_load(open(p)); d['system']['description']['value'] = html
        if e['price'] is not None and 'price' in d['system']: d['system']['price']['value'] = e['price']
        dump(p, d); log['gear'].append(nm)
    elif suf or e['name'] == 'Mag Boots':
        d = copy.deepcopy(MF); d['_id'] = mkid('pt2item:' + nm); d['name'] = nm; d['system']['identifier'] = ident(nm)
        d['system']['description']['value'] = html; d['system']['price']['value'] = e['price'] or 0
        if e['name'] == 'Mag Boots': d['folder'] = yaml.safe_load(open(IX['Breath Mask']))['folder']
        sub = 'modules' if suf else 'gear'
        yaml.safe_dump(d, open(f'{I}{sub}/{ident(nm)}.yml', 'w'), sort_keys=False, allow_unicode=True, width=200); log['new'].append(nm)
    else: log['unmatched'].append(nm)
print(len(log['weapons']), 'weapons', log['weapons']); print('new', log['new']); print('unmatched', log['unmatched']); print('gear', len(log['gear']), log['gear'][:60])
