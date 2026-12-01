"""Playtest 2 (v0.2.0): update class/subclass/option feature text, renames, new/removed features, level moves."""
import sys, os, json, glob, yaml, re
sys.path.insert(0, '.')
from gen_classes import new_feat, grant, load, SRC_HB, SRC_OD, ident, uuid, mkid
SRC = os.path.expanduser('~/work/neon-odyssey/packs/_source')
A = json.load(open(os.path.expanduser('~/work/build/outline.json')))
B = json.load(open(os.path.expanduser('~/work/build/v2/outline.json')))
RENAME = {'Silent Proxy': 'Proxy in Echoes', 'Grotesque Horror': 'Feed on Anguish', 'Roaring Devastation': 'Devastating Rampage',
  'Rusty Spikes': 'Scrap Trap', 'Arsenal Upgrade': 'Singularity Upgrade', 'Deploy Turret': 'Rivet Turrets', 'Flight': 'Flier',
  'Precision Protocol': 'Elimination Expert', 'Fast Hands': 'Quick or Dead', 'Heads Down': 'Shootout Survivor',
  'Perfected Exosuit': 'Perfected Exomech', 'Nanite Medicine': 'Nanite Cluster', 'Surgical Swarm': 'Surgical Cluster',
  'Battlefield Resuscitation': 'Infectious Intervention', 'Decisive Action': 'Shifting Tactics', 'Redacted Identity': 'Occultech Cipher',
  'Esoteric Revelation': 'Top-Secret Clearance', 'Rewrite the Truth': 'The Truth Is Classified', 'Abyssal Disintegration': 'Abyssal Study'}
SKIP = re.compile(r'^(Ability Score Improvement|Epic Boon|\w+ Subclass)$')
OD_SUBS = {s['name'] for s in B['overdrive']}

def units(O):
    u = {}
    for n, c in O['classes'].items():
        for f in c['features']: u[(n, n, f['name'])] = dict(f, opt=None, sub=None)
        for k, v in c['options'].items():
            for o in v: u[(n, n, o['name'])] = dict(o, opt=k, sub=None)
        for s in c['subclasses']:
            for f in s['features']: u[(n, f"{s['name']} {n}", f['name'])] = dict(f, opt=None, sub=s['name'])
    for s in O['overdrive']:
        for f in s['features']: u[(s['class'], f"{s['name']} {s['class']}", f['name'])] = dict(f, opt=None, sub=s['name'])
    return {k: v for k, v in u.items() if not SKIP.match(k[2])}
def desc(f): return (f"<p><em>{f['prereq']}</em></p>" if f.get('prereq') else '') + f['html']
def dump(p, d):
    with open(p, 'w') as fh: yaml.safe_dump(d, fh, sort_keys=False, allow_unicode=True, width=200)

a, b = units(A), units(B)
idx = {}
for p in glob.glob(SRC + '/features/**/*.yml', recursive=True):
    if p.endswith('_folder.yml'): continue
    d = load(p); idx.setdefault((d['system'].get('requirements'), d['name']), p)
def owner_path(cls, req):
    cid = ident(cls)
    if req == cls: return f'{SRC}/classes/{cid}/{cid}.yml'
    return f'{SRC}/classes/{cid}/{ident(req[:-len(cls) - 1])}.yml'
def grants(doc):
    return [x for x in doc['system']['advancement'].values() if x['type'] == 'ItemGrant' and x['title'] in ('Class Features', 'Subclass Features')]
def move_grant(cls, req, u, level):
    p = owner_path(cls, req); doc = load(p)
    for g in grants(doc): g['configuration']['items'] = [i for i in g['configuration']['items'] if i['uuid'] != u]
    if level is not None:
        g = next((g for g in grants(doc) if g['level'] == level), None)
        if g is None:
            sub = req[:-len(cls) - 1]
            g = grant(f'sig:{cls}:{sub}:{level}' if req != cls else f'ig:{cls}:{level}', level, [], 'Subclass Features' if req != cls else 'Class Features')
            doc['system']['advancement'][g['_id']] = g
        g['configuration']['items'].append({'uuid': u, 'optional': False, 'sort': 0})
    doc['system']['advancement'] = {k: v for k, v in doc['system']['advancement'].items() if not (v['type'] == 'ItemGrant' and v['title'] in ('Class Features', 'Subclass Features') and not v['configuration']['items'])}
    dump(p, doc)
def option_pool(cls, optname, u, add=True):
    p = owner_path(cls, cls); doc = load(p)
    for adv in doc['system']['advancement'].values():
        if adv['type'] == 'ItemChoice' and any(x['uuid'] == u or 'neon-odyssey.features' in x['uuid'] for x in adv['configuration'].get('pool', [])) and adv['title'] in (optname, 'Esoteric Secrets'):
            pool = adv['configuration']['pool']
            if add and not any(x['uuid'] == u for x in pool): pool.append({'uuid': u})
            if not add: adv['configuration']['pool'] = [x for x in pool if x['uuid'] != u]
    dump(p, doc)

log = {'text': [], 'manual': [], 'rename': [], 'new': [], 'removed': [], 'moved': []}
inv = {v: k for k, v in RENAME.items()}
for k, f in b.items():
    cls, req, name = k
    old = a.get(k) or (a.get((cls, req, inv[name])) if name in inv else None)
    if old is None: continue
    p = idx.get((req, old['name']))
    if not p: log['manual'].append(('nofile', k)); continue
    d = load(p); sy = d['system']
    if sy['description']['value'] == desc(old): sy['description']['value'] = desc(f)
    elif desc(old) != desc(f): log['manual'].append(('edited', k, os.path.relpath(p, SRC)))
    if old['name'] != name:
        d['name'] = name; sy['identifier'] = ident(name); log['rename'].append((old['name'], name))
    if desc(old) != desc(f): log['text'].append(name)
    if f.get('sub') in OD_SUBS or f.get('sub'):
        sy['source']['book'] = (SRC_OD if f['sub'] in OD_SUBS else SRC_HB)['book']
    if f.get('level') and old.get('level') != f['level']:
        sy.setdefault('prerequisites', {})['level'] = f['level']
        move_grant(cls, req, uuid('features', d['_id']), f['level']); log['moved'].append((name, old['level'], f['level']))
    if f.get('opt'):
        m = re.search(r'Level (\d+)\+', f.get('prereq') or ''); sy['prerequisites']['level'] = int(m.group(1)) if m else None
    np = p
    if old['name'] != name:
        np = os.path.join(os.path.dirname(p), ident(name) + (f"-{f['level']}" if f.get('level') else '') + '.yml'); os.remove(p)
    elif f.get('level') and old.get('level') != f['level']:
        np = re.sub(r'-\d+\.yml$', f"-{f['level']}.yml", p); os.remove(p)
    dump(np, d)
# removed
for k, f in a.items():
    cls, req, name = k
    if k in b or (name in RENAME and (cls, req, RENAME[name]) in b): continue
    p = idx.get((req, name))
    if not p: continue
    d = load(p); u = uuid('features', d['_id'])
    if f.get('opt'): option_pool(cls, f['opt'], u, add=False)
    else: move_grant(cls, req, u, None)
    os.remove(p); log['removed'].append(name)
# new
for k, f in b.items():
    cls, req, name = k
    if k in a or (name in inv and (cls, req, inv[name]) in a): continue
    cid = ident(cls); src = SRC_OD if f.get('sub') in OD_SUBS else SRC_HB
    if f.get('opt'):
        seed = f'opt:{cls}:{name}'; pr = f.get('prereq') or ''
        m = re.search(r'Level (\d+)\+', pr)
        sub_t = {'Esoteric Secrets': 'esotericSecret', 'Psi Shaping': 'psiShaping', 'Hypertech Schematics': 'hypertechSchematic', 'Primal Forms': 'primalForm', 'Primal Aspects': 'primalAspect'}[f['opt']]
        d = new_feat(name, desc(f), f['text'], level=int(m.group(1)) if m else None, req=cls, seed=seed, cls=cls, src=src, subtype=sub_t, repeatable='more than once' in f['text'])
        rel = f'{cid}/{ident(f["opt"])}/{ident(name)}.yml'
    else:
        seed = f'sfeat:{cls}:{f["sub"]}:{name}:{f["level"]}' if f.get('sub') else f'feat:{cls}:{name}:{f["level"]}'
        d = new_feat(name, f['html'], f['text'], level=f['level'], req=req, seed=seed, cls=cls, src=src)
        rel = f'{cid}/{ident(f["sub"]) if f.get("sub") else "class-features"}/{ident(name)}-{f["level"]}.yml'
    sib = glob.glob(os.path.join(SRC, 'features', os.path.dirname(rel), '*.yml'))
    sib = [s for s in sib if not s.endswith('_folder.yml')]
    d['folder'] = load(sib[0]).get('folder') if sib else None
    d['_stats'] = load(sib[0]).get('_stats') if sib else None
    d['_key'] = f"!items!{d['_id']}"; d.setdefault('flags', {}); d.setdefault('ownership', {'default': 0})
    dump(os.path.join(SRC, 'features', rel), d)
    u = uuid('features', d['_id'])
    if f.get('opt'): option_pool(cls, f['opt'], u)
    else: move_grant(cls, req, u, f['level'])
    log['new'].append((rel, len(d['system']['activities'])))
# book swap for subclass items
for s in B['overdrive'] + [dict(s, cls=c) for c, C in B['classes'].items() for s in C['subclasses']]:
    cls = s.get('class') or s['cls']; p = owner_path(cls, f"{s['name']} {cls}")
    if os.path.exists(p):
        d = load(p); d['system']['source']['book'] = (SRC_OD if s['name'] in OD_SUBS else SRC_HB)['book']; d['system']['description']['value'] = s['intro']['html'] if s['intro']['html'] else d['system']['description']['value']; dump(p, d)
json.dump(log, open(os.path.expanduser('~/work/build/v2/pt2_classes_log.json'), 'w'), indent=1)
print({k: len(v) for k, v in log.items()}); print('manual', log['manual']); print('new', log['new']); print('moved', log['moved'])
