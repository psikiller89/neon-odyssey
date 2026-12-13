"""v0.8.7: Neon weapons get a base-item key so Weapon Mastery applies to them; Juggernaut mastery limited to melee + Braced."""
import os, glob, yaml, re, json
R = os.path.expanduser('~/work/neon-odyssey/packs/_source/')
CAT = {'simpleM': 'sim', 'simpleR': 'sim', 'martialM': 'mar', 'martialR': 'mar'}
ids, jug = {}, []
for f in sorted(glob.glob(R + 'items/**/*.yml', recursive=True)):
    d = yaml.safe_load(open(f))
    if not isinstance(d, dict) or d.get('type') != 'weapon': continue
    t = d['system']['type']; key = re.sub(r'[^a-z0-9]', '', d['system']['identifier'])
    ids[key] = f"Compendium.neon-odyssey.items.Item.{d['_id']}"
    if t.get('baseItem') != key:
        t['baseItem'] = key
        yaml.safe_dump(d, open(f, 'w'), sort_keys=False, allow_unicode=True, width=200)
    if t['value'].endswith('M') or 'braced' in d['system'].get('properties', []): jug.append(f"weapon:{CAT[t['value']]}:{key}")
f = R + 'features/juggernaut/class-features/weapon-mastery-1.yml'
d = yaml.safe_load(open(f))
for a in d['system']['advancement'].values() if isinstance(d['system']['advancement'], dict) else d['system']['advancement']:
    if a.get('configuration', {}).get('mode') == 'mastery':
        for c in a['configuration']['choices']: c['pool'] = sorted(jug)
        if a.get('level') == 1: a['hint'] = '<p>Your training with weapons allows you to use the mastery properties of two kinds of Simple or Martial Melee weapons or Ranged weapons with the Braced property of your choice.</p>'
yaml.safe_dump(d, open(f, 'w'), sort_keys=False, allow_unicode=True, width=200)
json.dump(ids, open(os.path.expanduser('~/work/build/neon_weapon_ids.json'), 'w'))
print(len(ids), 'weapons;', len(jug), 'juggernaut mastery options')

# Class weapon proficiencies: Disciple = Simple + Martial with Light; Scoundrel = Simple + Martial with Finesse or Light.
mart = {}
for f in glob.glob(R + 'items/**/*.yml', recursive=True):
    w = yaml.safe_load(open(f))
    if isinstance(w, dict) and w.get('type') == 'weapon' and w['system']['type']['value'].startswith('martial'):
        mart[re.sub(r'[^a-z0-9]', '', w['system']['identifier'])] = set(w['system'].get('properties', []))
for cls, want in (('disciple', {'lgt'}), ('scoundrel', {'lgt', 'fin'})):
    f = R + f'classes/{cls}/{cls}.yml'
    d = yaml.safe_load(open(f))
    for a in d['system']['advancement'].values():
        if a.get('type') == 'Trait' and 'Weapon Proficiencies' in (a.get('title'), a.get('name')) and a.get('level') == 1:
            a['configuration']['grants'] = ['weapon:sim'] + [f'weapon:mar:{k}' for k, p in sorted(mart.items()) if p & want]
            print(cls, a['configuration']['grants'])
    yaml.safe_dump(d, open(f, 'w'), sort_keys=False, allow_unicode=True, width=200)

# Primalist Speech of the Untamed hint: Playtest 2 grants Clysmic.
f = R + 'classes/primalist/primalist.yml'
s = open(f).read().replace('hint: You know Primalistic, the secret language of Primalists.', 'hint: You know Clysmic, the language of Elementals, world souls, and creatures in tune with the forces of the wild.')
open(f, 'w').write(s)

# Cantrip damage scales by one die at levels 5/11/17 (dnd5e needs scaling.number set).
for f in glob.glob(R + 'spells/**/*.yml', recursive=True):
    d = yaml.safe_load(open(f))
    if not isinstance(d, dict) or d.get('type') != 'spell' or d['system'].get('level') != 0: continue
    ch = False
    for a in (d['system'].get('activities') or {}).values():
        for p in list((a.get('damage') or {}).get('parts') or []) + ([a['healing']] if a.get('healing') else []):
            sc = p.setdefault('scaling', {})
            if sc.get('mode') == 'whole' and sc.get('number') is None and not sc.get('formula'): sc['number'] = 1; ch = True
    if ch: yaml.safe_dump(d, open(f, 'w'), sort_keys=False, allow_unicode=True, width=200)
