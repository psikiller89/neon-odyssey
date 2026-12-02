"""v0.8.3: module Power Cell consumption, Dampener Padding Stealth, Mag Boots toggle (run from ~/work/build, PYTHONPATH=tools)."""
import os, yaml
from autoact import base_activity, mkid
R = os.path.expanduser('~/work/neon-odyssey/packs/_source/items/')
def load(f): return yaml.safe_load(open(R + f))
def save(f, d): yaml.safe_dump(d, open(R + f, 'w'), sort_keys=False, allow_unicode=True, width=200)
CELL = {'type': 'itemUses', 'value': '1', 'target': '', 'scaling': {'mode': '', 'formula': ''}}
for f in ['taser-barbs-weapon-module.yml', 'plasmic-supercharger-weapon-module.yml', 'attractor-plate-weapon-module.yml', 'deflection-circuitry.yml']:
    d = load('modules/' + f)
    for a in d['system']['activities'].values():
        if a['type'] != 'enchant': a['consumption']['targets'] = [dict(CELL)]
    save('modules/' + f, d); print('cell', d['name'])
f = 'modules/dampener-padding-armor-module.yml'; d = load(f); e = d['effects'][0]
if not any(c['key'] == 'system.properties' for c in e['system']['changes']):
    e['system']['changes'].append({'key': 'system.properties', 'value': '-stealthDisadvantage', 'priority': None, 'type': 'add', 'phase': 'initial', '_id': mkid('fix22:dampener')})
save(f, d)
f = 'gear/mag-boots.yml'; d = load(f); iid = d['_id']
a = base_activity('utility', f'fix22:{iid}:magboots', 'special', 'Mag Boots: Anchor / Release')
a['activation']['condition'] = 'Toggles the Floating (Zero-G) condition: anchored to a metal surface or floating'
d['system']['activities'] = {a['_id']: a}
desc = d['system']['description']['value']
if 'Floating (Zero-G)' not in desc:
    d['system']['description']['value'] = desc + '<p><em>Foundry:</em> use <strong>Mag Boots: Anchor / Release</strong> to remove or restore the Floating (Zero-G) condition while you walk on metal.</p>'
save(f, d); print('mag boots ok')
