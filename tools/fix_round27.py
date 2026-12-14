# Round 27: NPC token sizes, Call Wildling summon with Elemental/Monstrosity choice, Primal Form direct transform.
import os, glob, yaml
OUT = os.path.expanduser('~/work/neon-odyssey/packs/_source')
def load(p): return yaml.safe_load(open(p))
def dump(d, p): yaml.safe_dump(d, open(p, 'w'), sort_keys=False, allow_unicode=True, width=200)

SIZE = {'tiny': 0.5, 'sm': 1, 'med': 1, 'lg': 2, 'huge': 3, 'grg': 4}
n = 0
for p in glob.glob(f'{OUT}/bestiary/**/*.yml', recursive=True):
    d = load(p)
    if not isinstance(d, dict) or d.get('type') != 'npc': continue
    s = SIZE.get(d.get('system', {}).get('traits', {}).get('size'))
    pt = d.get('prototypeToken')
    if s is None or pt is None or (pt.get('width'), pt.get('height')) == (s, s): continue
    pt['width'] = pt['height'] = s
    dump(d, p); n += 1
print('token sizes', n)

p = f'{OUT}/features/primalist/class-features/primal-channel-2.yml'
d = load(p)
acts = d['system']['activities']
spell = load(f'{OUT}/spells/level-1/autonomous-assistant.yml')
summon = next(a for a in spell['system']['activities'].values() if a['type'] == 'summon')
cw = next(a for a in acts.values() if a['name'] == 'Call Wildling')
new = {k: cw[k] for k in ('_id', 'name', 'img', 'sort', 'activation', 'consumption', 'description', 'duration', 'effects', 'range', 'target', 'uses', 'flags', 'visibility')}
new.update(type='summon', bonuses=summon['bonuses'], match=summon['match'], profiles=summon['profiles'],
           summon={'mode': '', 'prompt': True}, creatureSizes=[], creatureTypes=['elemental', 'monstrosity'])
new['description']['chatFlavor'] = 'Casts Autonomous Assistant without a spell slot: Elemental or Monstrosity (your choice); disappears when you finish a Long Rest.'
acts[cw['_id']] = new
tr = next(a for a in acts.values() if a['type'] == 'transform')
tr['transform']['mode'] = ''
dump(d, p)
print('primal channel ok')
