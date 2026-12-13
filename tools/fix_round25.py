"""v0.8.7: Outrunner custom background gets 2 Vehicle Proficiencies; Playtest 2 backgrounds' option B is $2,500."""
import os, glob, yaml, hashlib, string
R = os.path.expanduser('~/work/neon-odyssey/packs/_source/origins/backgrounds/')
A = string.ascii_letters + string.digits
mkid = lambda s: ''.join(A[b % len(A)] for b in hashlib.sha256(s.encode()).digest()[:16])
for f in glob.glob(R + '*.yml'):
    d = yaml.safe_load(open(f))
    if d.get('type') != 'background': continue
    d['system']['wealth'] = '2500'
    adv = d['system']['advancement']
    if d['system'].get('identifier') == 'outrunner' and not any(a.get('title') == 'Vehicle Proficiencies' for a in adv.values()):
        new = {}
        for k, a in adv.items():
            if a.get('title') == 'Languages':
                i = mkid('bg:veh')
                new[i] = {'_id': i, 'type': 'Trait', 'configuration': {'mode': 'default', 'allowReplacements': False, 'grants': [], 'choices': [{'count': 2, 'pool': ['tool:vehicle:*']}]},
                          'value': {'chosen': []}, 'level': 0, 'title': 'Vehicle Proficiencies', 'hint': 'Light Planetary recommended.'}
            new[k] = a
        d['system']['advancement'] = new
        print('outrunner vehicle trait added')
    yaml.safe_dump(d, open(f, 'w'), sort_keys=False, allow_unicode=True, width=200)
