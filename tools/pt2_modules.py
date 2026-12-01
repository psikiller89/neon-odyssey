"""Playtest 2 weapon/armor modules: equipment items with an Install enchantment (+ rider buttons/effects); Tactical Computer Close Quarters."""
import os, copy, glob, yaml
from autoact import base_activity, mkid
S = os.path.expanduser('~/work/neon-odyssey/packs/_source/')
FL = yaml.safe_load(open(S + 'items/gear/flashlight.yml'))
TPL = yaml.safe_load(open(S + 'features/cryptist/esoteric-secrets/mystery-of-the-duel.yml'))
TACT = next(a for a in TPL['system']['activities'].values() if a['type'] == 'enchant'); TEFF = TPL['effects'][0]
def chg(k, t, v, seed): return {'key': k, 'value': str(v), 'priority': None, 'type': t, 'phase': 'initial', '_id': mkid(f'pt2mod:{seed}:{k}:{v}')}
def eff(iid, name, typ, changes, img, transfer=False):
    e = copy.deepcopy(TEFF); eid = mkid(f'pt2mod:{iid}:{name}')
    e.update(_id=eid, name=name, img=img, type=typ, transfer=transfer, disabled=False, description='')
    e['system'] = {'magical': False, 'changes': [chg(k, t, v, f'{iid}:{name}') for k, t, v in changes]} if typ == 'enchantment' else {'changes': [chg(k, t, v, f'{iid}:{name}') for k, t, v in changes]}
    e['_key'] = f'!items.effects!{iid}.{eid}'; return e
def enchant(iid, label, rtype, cats, effs, racts=(), reffs=()):
    a = copy.deepcopy(TACT); a['_id'] = mkid(f'pt2mod:{iid}:install'); a['name'] = label
    a['activation'] = {'type': 'special', 'value': None, 'override': False, 'condition': ''}
    a['consumption'] = {'scaling': {'allowed': False, 'max': ''}, 'spellSlot': False, 'targets': []}
    a['restrictions'] = {'allowMagical': True, 'categories': cats, 'properties': [], 'type': rtype}
    a['effects'] = [{'_id': e['_id'], 'uuid': None, 'level': {'min': None, 'max': None}, 'riders': {'activity': list(racts), 'effect': list(reffs), 'item': []}} for e in effs]
    return a
def part(n, d, t, flat=''):
    return {'number': n, 'denomination': d, 'bonus': '', 'types': [t], 'custom': {'enabled': bool(flat), 'formula': flat}, 'scaling': {'mode': '', 'number': None, 'formula': ''}}
def ract(iid, typ, name, act, cond='', roll=None, dmg=None, uses=None, rng=None):
    a = base_activity(typ, f'pt2mod:{iid}:{name}', act, name); a['activation']['condition'] = cond; a['consumption']['spellSlot'] = False
    if roll: a['roll'] = {'formula': roll, 'name': name, 'prompt': False, 'visible': True}
    if dmg: a['damage'] = {'critical': {'allow': False, 'bonus': ''}, 'parts': dmg}
    if uses: a['uses'] = {'spent': 0, 'recovery': [], 'max': str(uses)}; a['consumption']['targets'] = [{'type': 'activityUses', 'value': '1', 'target': '', 'scaling': {}}]
    if rng: a['range'] = {'override': True, 'units': 'ft', 'value': str(rng), 'special': ''}
    return a
ARM = ['light', 'medium', 'heavy']
SPEC = {  # file prefix: (kind, [enchant variants: (label, changes)], categories, [rider acts], [rider actor effects])
 'composite-weave': ('armor', [('Composite Weave', [('system.armor.value', 'add', 1)])], ARM, [], []),
 'dynasteel-plating': ('armor', [('Dynasteel Plating', [('system.armor.value', 'add', 2), ('system.strength', 'upgrade', 15)])], ['heavy'], [], []),
 'powered-exoskeleton': ('armor', [('Powered Exoskeleton', [('system.strength', 'override', 0)])], ARM, [], []),
 'dive-suit': ('armor', [('Dive Suit', [])], ARM, [], [('Dive Suit: Swim Speed', [('system.attributes.movement.swim', 'upgrade', '@attributes.movement.walk + 20')])]),
 'free-climb-grips': ('armor', [('Free-Climb Grips', [])], ARM, [], [('Free-Climb Grips: Climb Speed', [('system.attributes.movement.climb', 'upgrade', '@attributes.movement.walk')])]),
 'energy-shell': ('armor', [('Energy Shell', [])], ARM, [('utility', 'Energy Shell', 'reaction', 'You take damage of the chosen type', '1d6 + 1', None, 5, None)], []),
 'contact-threat-deterrence': ('armor', [('Contact Threat Deterrence', [])], ARM, [('damage', 'Contact Spikes', 'special', 'Start your turn Grappled or Restrained', None, [part(1, 8, 'piercing')], None, None)], []),
 'bombard-array': ('armor', [('Bombard Array', [])], ['medium', 'heavy'], [('utility', 'Bombard Array: Fire Grenade', 'action', 'Utilize action; uses the grenade\'s own effect', None, None, 5, 120)], []),
 'micro-rocketry-greaves': ('armor', [('Micro-Rocketry Greaves', [])], ARM, [('utility', 'Micro-Rocket Jump', 'special', 'When you move: jump up to your Speed', None, None, 5, None)], []),
 'neural-interlink': ('weapon', [(f'Neural Interlink ({n})', [('activities[attack].attack.ability', 'override', k)]) for k, n in [('int', 'Intelligence'), ('wis', 'Wisdom'), ('cha', 'Charisma')]], [], [], []),
 'power-converter': ('weapon', [(f'Power Converter ({t.title()})', [('system.damage.base.types', 'add', t)]) for t in ['acid', 'fire', 'cold', 'lightning', 'thunder', 'radiant']], [], [], []),
 'taser-barbs': ('weapon', [('Taser Barbs', [])], [], [('damage', 'Taser Barbs', 'special', 'On a hit, expend 1 Power Cell use; the target can\'t take Reactions until the start of your next turn', None, [part(None, None, 'lightning', '1')], None, None)], []),
 'plasmic-supercharger': ('weapon', [('Plasmic Supercharger', [])], [], [('damage', 'Plasma Discharge', 'special', 'On a miss, expend 1 Power Cell use', None, [part(1, 6, 'lightning')], None, None)], []),
 'toxin-reservoir': ('weapon', [('Toxin Reservoir', [])], [], [('utility', 'Toxin Reservoir: Administer Poison', 'special', 'On a hit; reload a dose as a Bonus Action', None, None, 3, None)], []),
 'attractor-plate': ('weapon', [('Attractor Plate', [])], [], [('utility', 'Attractor Plate: Magnetic Grapple', 'bonus', 'After a hit, expend 1 Power Cell use to Grapple the target', None, None, None, None)], []),
 'deflection-circuitry': ('weapon', [('Deflection Circuitry', [])], [], [('utility', 'Deflection Circuitry', 'reaction', 'Hit by a ranged attack dealing Force, Lightning or Radiant damage; expend 1 Power Cell use', '1d4', None, None, None)], []),
}
n = 0
for f in sorted(glob.glob(S + 'items/modules/*.yml')):
    if f.endswith('_folder.yml'): continue
    d = yaml.safe_load(open(f)); iid = d['_id']; key = next((k for k in SPEC if os.path.basename(f).startswith(k)), None)
    kind = 'armor' if '(Armor Module)' in d['name'] else 'weapon'
    kind, variants, cats, racts, reffs = SPEC.get(key) or (kind, [(d['name'].split(' (')[0], [])], ARM if kind == 'armor' else [], [], [])
    sys = copy.deepcopy(FL['system']); old = d['system']
    for k in ('quantity', 'weight', 'price', 'description', 'source', 'identifier', 'rarity'): 
        if k in old: sys[k] = old[k]
    sys['type'] = {'value': 'trinket', 'baseItem': ''}; sys['equipped'] = False
    d['type'] = 'equipment'; d['system'] = sys
    ra = [ract(iid, *r) for r in racts]
    re_ = [eff(iid, nm, 'base', ch, d['img'], transfer=True) for nm, ch in reffs]
    ee = [eff(iid, lab, 'enchantment', [('name', 'add', f' ({lab})')] + ch, d['img']) for lab, ch in variants]
    inst = enchant(iid, 'Install on ' + ('Armor' if kind == 'armor' else 'Weapon'), 'equipment' if kind == 'armor' else 'weapon', cats, ee, [a['_id'] for a in ra], [e['_id'] for e in re_])
    sys['activities'] = {a['_id']: a for a in [inst] + ra}
    d['effects'] = ee + re_
    yaml.safe_dump(d, open(f, 'w'), sort_keys=False, allow_unicode=True, width=200); n += 1
# Tactical Computer: Close Quarters on a held Ranged weapon
p = S + 'features/enforcer/cyberguard/implant-tactical-computer.yml'; d = yaml.safe_load(open(p)); iid = d['_id']
d['effects'] = [e for e in d['effects'] if e['type'] != 'enchantment']
ce = eff(iid, 'Tactical Computer: Close Quarters', 'enchantment', [('system.properties', 'add', 'closeQuarters')], d['img'])
a = enchant(iid, 'Close Quarters (Ranged Weapon)', 'weapon', [], [ce]); a['activation']['type'] = 'special'
d['system'].setdefault('activities', {}); d['system']['activities'] = {a['_id']: a}; d['effects'].append(ce)
yaml.safe_dump(d, open(p, 'w'), sort_keys=False, allow_unicode=True, width=200)
print('modules', n)
