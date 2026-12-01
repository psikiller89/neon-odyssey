"""Playtest 2: regenerate auto-built activities/uses for changed features whose automation was never hand-edited."""
import sys, os, json, re, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_classes import dc_abil, load
from autoact import build_activity, uses_of
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pt2_classes.py')).read()
exec(src.split('a, b = units(A)')[0])
a, b = units(A), units(B)
inv = {v: k for k, v in RENAME.items()}
idx = {}
for p in glob.glob(SRC + '/features/**/*.yml', recursive=True):
    if p.endswith('_folder.yml'): continue
    d = load(p); idx.setdefault((d['system'].get('requirements'), d['name']), p)
def norm(acts):
    out = []
    for x in acts.values():
        x = copy.deepcopy(x); x.pop('_id', None); x.pop('sort', None)
        if x.get('consumption'): [t.pop('target', None) for t in x['consumption'].get('targets', [])]
        out.append(json.dumps(x, sort_keys=True))
    return sorted(out)
def auto(text, seed, cls):
    u = uses_of(text)
    act = build_activity(text, seed, dc_ability=dc_abil(cls, text), consume_uses=bool(u['max']))
    return u, act
regen, manual, same = [], [], 0
for k, f in b.items():
    cls, req, name = k
    o = a.get(k) or (a.get((cls, req, inv[name])) if name in inv else None)
    if not o or o['text'] == f['text']: continue
    p = idx.get((req, name))
    if not p: continue
    d = load(p); sy = d['system']
    aid = next(iter(sy['activities']), None)
    seed = 'x'
    u1, a1 = auto(o['text'], seed, cls); u2, a2 = auto(f['text'], seed, cls)
    if norm({0: a1} if a1 else {}) == norm({0: a2} if a2 else {}) and u1 == u2: same += 1; continue
    cur_ok = norm(sy['activities']) == norm({0: a1} if a1 else {}) and {kk: sy['uses'].get(kk) for kk in u1} == u1 and not d.get('effects')
    if cur_ok:
        sy['uses'] = u2
        if a2: a2['_id'] = aid or a2['_id']; sy['activities'] = {a2['_id']: a2}
        else: sy['activities'] = {}
        dump(p, d); regen.append(f'{req} | {name}')
    else: manual.append(f'{req} | {name}')
json.dump({'regen': regen, 'manual': manual}, open(os.path.expanduser('~/work/build/v2/reauto.json'), 'w'), indent=1)
print('same', same, 'regen', len(regen), 'manual', len(manual)); print('MANUAL:', '; '.join(manual))
