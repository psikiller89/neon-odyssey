# Playtest 2 spell + class spell-list migration. Run from ~/work/build.
import os, sys, json, copy, yaml
sys.path.insert(0, os.path.dirname(__file__))
from common import *
import gen_spells as G
SRC = os.path.expanduser('~/work/neon-odyssey/packs/_source')
A = {s['name']: s for s in json.load(open(os.path.expanduser('~/work/build/outline.json')))['spells']}
B = {s['name']: s for s in json.load(open(os.path.expanduser('~/work/build/v2/outline.json')))['spells']}
def fix(s):
    s = dict(s); s['level'] = int(s['level']) if str(s['level']).isdigit() else 0
    import ast
    if isinstance(s['classes'], str): s['classes'] = ast.literal_eval(s['classes'])
    if isinstance(s['props'], str): s['props'] = ast.literal_eval(s['props'])
    return s
log = json.load(open(os.path.expanduser('~/work/build/v2/pt2_spells_log.json'))) if '--lists-only' in sys.argv else {}
for n, b in ({} if '--lists-only' in sys.argv else B).items():
    a = A.get(n); b = fix(b)
    if a and a['html'] == B[n]['html'] and a['school'] == B[n]['school'] and a['props'] == B[n]['props']: continue
    new = G.build_spell(b)
    p = f"{SRC}/spells/level-{b['level']}/{ident(n)}.yml"
    if os.path.exists(p):
        d = yaml.safe_load(open(p)); old = G.build_spell(fix(a))
        sy = d['system']
        for k in ('description', 'activation', 'duration', 'range', 'school', 'properties', 'materials'):
            sy[k] = new['system'][k] if k != 'description' else {**sy['description'], 'value': new['system']['description']['value']}
        if json.dumps(sy['activities'], sort_keys=True) == json.dumps(old['system']['activities'], sort_keys=True):
            sy['activities'] = new['system']['activities']; log[n] = 'regen'
        else: log[n] = 'manual-acts'
    else:
        ref = yaml.safe_load(open(next(os.path.join(f"{SRC}/spells/level-{b['level']}", f) for f in sorted(os.listdir(f"{SRC}/spells/level-{b['level']}")) if f != '_folder.yml')))
        d = new; d['folder'] = ref['folder']; d['_stats'] = ref.get('_stats', {}); d['_key'] = f"!items!{d['_id']}"
        for k in ('ownership', 'flags'):
            if k in ref: d[k] = copy.deepcopy(ref[k])
        log[n] = 'new'
    yaml.safe_dump(d, open(p, 'w'), sort_keys=False, allow_unicode=True, width=200)
# class lists
L = json.load(open(os.path.expanduser('~/work/build/v2/splists.json')))
CS = uuid('spells', spell_id('Cosmic Smite'))
def res(n):
    if n.startswith('Cosmic Smite') and n != 'Cosmic Smite (Divine Smite)': return CS
    u, *_ , kind = resolve_spell(n)
    return None if kind == 'phb' else u
jp = f'{SRC}/spell-lists/neon-odyssey-spell-lists.yml'
j = yaml.safe_load(open(jp))
for pg in j['pages']:
    cl = pg['name'].split()[0]
    u1 = {res(n) for n in L['v1'][cl]} - {None}; u2 = {res(n) for n in L['v2'][cl]} - {None}
    for n in L['v2'][cl]:
        if res(n) is None: print('UNRESOLVED', cl, n)
    sp = pg['system']['spells']
    NEO = 'Compendium.neon-odyssey.'
    rem = [u for u in u1 - u2 if u in sp and not u.startswith(NEO)]; add = [u for u in u2 - u1 if u not in sp and not u.startswith(NEO)]
    pg['system']['spells'] = [u for u in sp if u not in rem] + sorted(add)
    for n, b in B.items():
        u = CS if n == 'Cosmic Smite' else uuid('spells', spell_id(n)); tag = cl in fix(b)['classes']
        if n in A and (cl in fix(A[n])['classes']) == tag: continue
        if tag and u not in pg['system']['spells']: pg['system']['spells'].append(u); add.append(u)
        if not tag and u in pg['system']['spells']: pg['system']['spells'].remove(u); rem.append(u)
    for cl2, n in (('Tracer', 'Harmonic Bond'), ('Primalist', 'Summon Arcadian')):
        u = uuid('spells', spell_id(n))
        if cl == cl2 and u not in pg['system']['spells']: pg['system']['spells'].append(u); add.append(u)
    log[cl] = {'add': add, 'rem': rem}
yaml.safe_dump(j, open(jp, 'w'), sort_keys=False, allow_unicode=True, width=200)
json.dump(log, open(os.path.expanduser('~/work/build/v2/pt2_spells_log.json'), 'w'), indent=1)
print(json.dumps(log, indent=0)[:4000])
