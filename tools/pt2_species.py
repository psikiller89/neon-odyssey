"""Playtest 2 species trait migration (run from ~/work/build with PYTHONPATH=tools)."""
import os, re, json, glob, yaml, sys
from common import ident, norm, uuid, write
import gen_origins as G
SRC = os.path.expanduser('~/work/neon-odyssey/packs/_source/origins')
V1 = json.load(open(os.path.expanduser('~/work/build/v2/species_v1.json')))
V2 = json.load(open(os.path.expanduser('~/work/build/v2/species_v2.json')))
RENAME = {('benthos','Deep Born'):'born-of-the-deep', ('dathu','Chitinous Hide'):'corrosive-blood', ('dathu','Swarming Fury'):'swarm-survival',
  ('isotron','Hardlight Body'):'hard-light-body', ('motlien','Slapstick Physics'):'toon-force', ('motlien','Squash and Stretch'):'honkweave',
  ('murexian','Aquatic'):'amphibious', ('oculok','Shaping Touch'):'metal-shaper', ('oozoid','Amorphous Ooze'):'amorphous',
  ('pakku','Enzyme Infusion'):'dissolving-enzymes', ('terminox','Reactive Adaptation'):'adaptive-plating', ('varg','Siphoned Vitality'):'distant-desire',
  ('zeticulan','Aversion Field'):'repulsion-field', ('greeble','Tremorsense'):'darkvision'}
NEW = {('clawderan','Claws'),('jozza','Bite'),('jenovan','Force Strike'),('poggle','Turn of Fortune'),('yoggoth','Elder Mind'),
  ('oozoid','Amphibious'),('cygnian','Divine Ascent'),('pakku','Deadly Aim')}
KEEP = re.compile(r'^(lineage-|scything-claws-weapon)')
REMOVE = {'cygnian/starfall','oozoid/acid-resistance','pakku/prickly-skin','varg/the-pit-within'}
def files(sid): return {os.path.basename(p)[:-4]: p for p in glob.glob(f'{SRC}/species-traits/{sid}/*.yml') if not p.endswith('_folder.yml')}
def fold(sp, sid, v2):
    fs = files(sid); out = []
    for t in sp['traits']:
        key = RENAME.get((sid, t['name'])) if v2 else None
        if key and key not in fs: key = None
        known = (key or ident(t['name'])) in fs or (v2 and (sid, t['name']) in NEW)
        if not known and out:
            out[-1] = dict(out[-1], html=out[-1]['html'] + t['html'], text=out[-1]['text'] + ' ' + t['text']); continue
        out.append(dict(t, file=key or ident(t['name'])))
    return out
def strip(html): return re.sub(r'^<p><strong>[^<]*</strong>\s*', '<p>', html)
log = {'changed': [], 'renamed': [], 'new': [], 'removed': [], 'same': 0}
v1 = {s['name']: s for s in V1}
for sp in V2:
    sid = ident(sp['name']); fs = files(sid)
    olds = {t['file']: t for t in fold(v1.get(sp['name'], {'traits': []}), sid, False)}
    spy = f'{SRC}/species/{sid}.yml'; S = yaml.safe_load(open(spy))
    adv = S['system']['advancement']
    grant = next(a for a in adv.values() if a['type'] == 'ItemGrant')
    seen = set()
    for t in fold(sp, sid, True):
        f = t['file']; seen.add(f)
        if f not in fs:
            sib = yaml.safe_load(open(next(iter(fs.values()))))
            d = G.feat(t['name'], strip(t['html']), t['text'], seed=f'sptrait:{sp["name"]}:{t["name"]}', typ='race', subtype='', req=sp['name'], img=sib['img'], folder=sib['folder'])
            d['system']['source'] = dict(sib['system']['source'])
            write('origins', f'species-traits/{sid}/{ident(t["name"])}.yml', d)
            grant['configuration']['items'].append({'uuid': uuid('origins', d['_id']), 'optional': False, 'sort': 0})
            log['new'].append(f'{sid}/{t["name"]}'); continue
        D = yaml.safe_load(open(fs[f])); ch = False
        if D['name'] != t['name'] and ident(D['name']) != ident(t['name']):
            log['renamed'].append(f'{sid}: {D["name"]} -> {t["name"]}'); D['name'] = t['name']; D['system']['identifier'] = ident(t['name']); ch = True
        o = olds.get(f)
        if not o or norm(o['text']) != norm(t['text']):
            old = D['system']['description']['value']; i = old.find('<h4>')
            D['system']['description']['value'] = strip(t['html']) + (old[i:] if i >= 0 else '')
            log['changed'].append(f'{sid}/{t["name"]}'); ch = True
        else: log['same'] += 1
        if ch:
            nf = f'{SRC}/species-traits/{sid}/{ident(t["name"])}.yml'
            yaml.safe_dump(D, open(nf, 'w'), allow_unicode=True, sort_keys=False, width=1e9)
            if nf != fs[f]: os.remove(fs[f])
    for f, p in fs.items():
        if f in seen or KEEP.match(f): continue
        assert f'{sid}/{f}' in REMOVE, f'{sid}/{f}'
        _id = yaml.safe_load(open(p))['_id']; os.remove(p); log['removed'].append(f'{sid}/{f}')
        for a in adv.values():
            c = a['configuration']
            for k in ('items', 'pool'):
                if k in c: c[k] = [x for x in c[k] if not x['uuid'].endswith(_id)]
    yaml.safe_dump(S, open(spy, 'w'), allow_unicode=True, sort_keys=False, width=1e9)
json.dump(log, open(os.path.expanduser('~/work/build/v2/pt2_species_log.json'), 'w'), indent=1)
print({k: (len(v) if isinstance(v, list) else v) for k, v in log.items()}); print(json.dumps({k: log[k] for k in ('renamed','new','removed')}))
print('CHANGED', log['changed'])
