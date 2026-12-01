# Sync subclass "X Spells" ItemGrant advancements with the Playtest 2 table text in their descriptions. Run from ~/work/build.
import os, sys, re, glob, json, yaml
sys.path.insert(0, os.path.dirname(__file__))
from common import resolve_spell, uuid, spell_id
APPLY = '--apply' in sys.argv
FEAT = os.path.expanduser('~/work/neon-odyssey/packs/_source/features')
CS = uuid('spells', spell_id('Cosmic Smite'))
def res(n):
    if n == 'Cosmic Smite': return CS, 'new'
    u, _, _, k = resolve_spell(n); return u, k
names = {}
for f in glob.glob(os.path.expanduser('~/work/neon-odyssey/packs/_source/spells/*/*.yml')):
    d = yaml.safe_load(open(f)); names[d['_id']] = d['name']
nm = lambda u: names.get(u.split('.')[-1], u.split('.')[-1])
for p in sorted(glob.glob(f'{FEAT}/*/*/*-spells-*.yml')):
    d = yaml.safe_load(open(p)); sy = d['system']; h = sy['description']['value']
    advs = sorted([a for a in sy.get('advancement', {}).values() if a['type'] == 'ItemGrant'], key=lambda a: a['level'])
    if not advs: continue
    i = h.find('prepared.'); t = h[i:] if i >= 0 else h
    t = re.sub(r'</?p>', ' ', t)
    rows = [re.findall(r'<em>(.*?)</em>', r) for r in re.split(r'(?<=</em>)\*?\s+(?=<em>)', t)]
    rows = [[y.strip(' ,*') for x in r for y in re.sub(r'<[^>]+>', '', x).split(',')] for r in rows]
    rows = [[x for x in r if x] for r in rows if r]
    ok = lambda n: res(n)[1] != 'phb'
    i = 0
    while i < len(rows) - 1:
        a, b = rows[i][-1], rows[i + 1][0]
        if not ok(a) and ok(f'{a} {b}'):
            rows[i][-1] = f'{a} {b}'; rows[i + 1] = rows[i + 1][1:]
            if not rows[i + 1]: rows.pop(i + 1)
            continue
        i += 1
    if len(rows) == len(advs) + 1: rows = [rows[0] + rows[1]] + rows[2:]
    if 'deepsworn' in p: rows[0] = [x for x in rows[0] if x != 'Disintegrate']
    if len(rows) != len(advs):
        print('ROWMISMATCH', p.split('features/')[1], len(rows), len(advs), rows); continue
    ch = False
    for a, r in zip(advs, rows):
        cur = [it['uuid'] for it in a['configuration']['items']]
        new = [res(n) for n in r]
        if sorted(cur) != sorted(u for u, _ in new):
            print(p.split('features/')[1], a['level'], [nm(u) for u in cur], '=>', r)
            a['configuration']['items'] = [{'uuid': u, 'optional': k == 'phb', 'sort': 0} for u, k in new]; ch = True
    if ch and APPLY: yaml.safe_dump(d, open(p, 'w'), sort_keys=False, allow_unicode=True, width=200)
