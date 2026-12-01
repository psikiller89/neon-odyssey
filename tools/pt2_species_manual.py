"""Playtest 2 species trait mechanics (idempotent)."""
import os, yaml
import pt2_lib
from pt2_lib import F, P
pt2_lib.FEAT = os.path.expanduser('~/work/neon-odyssey/packs/_source/origins/species-traits/')
SP = os.path.expanduser('~/work/neon-odyssey/packs/_source/origins/species/')
CL = lambda d: f'(1 + min(1, floor(@details.level / 5)) + min(1, floor(@details.level / 11)) + min(1, floor(@details.level / 17)))d{d}'
def first(f): return next(iter(f.acts.values()))
def dr(f, *types, choose=False):
    f.d['effects'] = []
    for i, t in enumerate(types):
        e = f.effect(f'{f.d["name"]} ({t.title()})' if choose else f.d['name'], [('system.traits.dr.value', 'add', t)], transfer=True)
        if choose and i: next(x for x in f.d['effects'] if x['_id'] == e)['disabled'] = True
def speed(f, mv, val):
    f.d['effects'] = [e for e in f.d['effects'] if 'movement' not in str(e)]
    f.effect(f.d['name'], [(f'system.attributes.movement.{mv}', 'upgrade', val)], transfer=True)
with F('gorgonite/beam.yml') as f:
    x = first(f); x['damage']['parts'] = [P(types=['necrotic'], formula=CL(10))]; x['damage']['onSave'] = 'half'
with F('laika/bite.yml') as f: first(f)['damage']['parts'][0]['denomination'] = 6
with F('saurian/natural-weapon.yml') as f:
    first(f)['damage'] = {'critical': {'allow': False, 'bonus': ''}, 'includeBase': False, 'parts': [P(1, 8, ['bludgeoning', 'piercing', 'slashing'], bonus='@mod')]}
with F('nilari/void-acclimation.yml') as f: dr(f, 'necrotic', 'psychic', choose=True)
with F('benthos/deep-born.yml') as f: dr(f, 'necrotic', 'psychic', choose=True)
with F('varg/hollow-flesh.yml') as f: dr(f, 'cold', 'necrotic', choose=True)
with F('tekal/crystalline-resilience.yml') as f: dr(f, 'radiant')
with F('dathu/chitinous-hide.yml') as f: dr(f, 'acid')
with F('yoggoth/elder-mind.yml') as f: dr(f, 'psychic')
with F('oozoid/amorphous-ooze.yml') as f: dr(f, 'acid')
with F('oozoid/amphibious.yml') as f: speed(f, 'swim', '@attributes.movement.walk')
with F('nematoan/amphibious.yml') as f: speed(f, 'swim', '@attributes.movement.walk')
with F('cygnian/divine-ascent.yml') as f: speed(f, 'fly', 'floor(@attributes.movement.walk / 2)')
with F('bitling/swift.yml') as f: speed(f, 'walk', '40')
with F('dathu/acid-spray.yml') as f:
    f.sy['activities'] = {}
    f.add('save', 'Acid Spray', 'bonus', uses=True, dmg=[P(types=['acid'], formula=CL(8))], save='dex', onsave='half', tmpl=('line', 30), dc='con')['target']['template']['width'] = '5'
with F('varg/drain-energy.yml') as f:
    f.sy['activities'] = {}
    f.add('save', 'Drain Energy', 'bonus', uses=True, rng=60, dmg=[P(types=['necrotic'], formula=CL(8))], save='con', onsave='half', dc='con')
with F('solari/lightbringers-glare.yml') as f:
    f.sy['activities'] = {}
    f.add('damage', 'Lightbringer’s Glare', 'bonus', uses=True, dmg=[P(1, 6, ['radiant'], bonus='@prof')], tmpl=('radius', 15))
with F('volcar/molten-form.yml') as f:
    x = next(v for v in f.acts.values() if v['type'] == 'damage'); x['damage']['parts'] = [P(types=['fire'], formula=CL(6))]
with F('zeticulan/aversion-field.yml') as f:
    x = first(f); x['target']['template'].update({'type': 'radius', 'size': '15'}); x['activation']['type'] = 'bonus'
for p in ('yaungu/frozen-soul.yml', 'zephursa/soothing-stare.yml'):
    with F(p) as f: first(f)['activation']['type'] = 'bonus'
with F('poggle/turn-of-fortune.yml') as f:
    f.sy['activities'] = {}
    f.add('utility', 'Turn of Fortune', 'special', uses=True, cond='When you hit a target with an attack roll')['roll'] = {'formula': '2d6', 'name': 'Misfortune', 'prompt': False, 'visible': True}
with F('poggle/dealers-favor.yml') as f:
    f.uses('@prof'); f.sy['activities'] = {}
    f.add('utility', 'Luck Die', 'reaction', uses=True, rng=10)['roll'] = {'formula': '1d6', 'name': 'Luck Die', 'prompt': False, 'visible': True}
with F('pakku/deadly-aim.yml') as f:
    f.uses(1, 'sr'); f.sy['activities'] = {}; f.add('utility', 'Deadly Aim', 'special', uses=True, cond='When you miss with an attack roll')
with F('jenovan/force-strike.yml') as f:
    x = first(f); x['activation']['type'] = 'special'; x['name'] = 'Force Strike'
for sid, fn in (('greeble', lambda s: s['senses']['ranges'].update(darkvision=None, tremorsense=60)),
                ('zephursa', lambda s: next(a for a in s['advancement'].values() if a['type'] == 'Size')['configuration'].update(sizes=['sm', 'med']))):
    d = yaml.safe_load(open(SP + sid + '.yml')); fn(d['system'])
    yaml.safe_dump(d, open(SP + sid + '.yml', 'w'), allow_unicode=True, sort_keys=False, width=1e9)
print('ok')
