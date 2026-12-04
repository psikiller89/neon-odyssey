"""v0.8.5: ship weapons that add the crew's PB use @flags.neon-odyssey.crewPB (vehicles have no @prof)."""
import os, glob, yaml
R = os.path.expanduser('~/work/neon-odyssey/packs/_source/bestiary/')
for f in glob.glob(R + 'vehicles/*.yml') + glob.glob(R + 'enemy-starships/*.yml'):
    d = yaml.safe_load(open(f))
    if d.get('type') != 'vehicle': continue
    n = 0
    for it in d.get('items', []):
        for a in it['system'].get('activities', {}).values():
            b = a.get('attack', {}).get('bonus')
            if b and '@prof' in b: a['attack']['bonus'] = b.replace('@prof', '@flags.neon-odyssey.crewPB'); n += 1
    d.setdefault('flags', {}).setdefault('neon-odyssey', {}).setdefault('crewPB', 0)
    yaml.safe_dump(d, open(f, 'w'), sort_keys=False, allow_unicode=True, width=200)
    if n: print(d['name'], n)
