"""Playtest 2 origin feats + 24 backgrounds (run from ~/work/build, PYTHONPATH=tools)."""
import os, re, json, glob, yaml
from common import ident, norm, uuid, write, SRC_HB
from autoact import mkid
from outline import Item
import gen_origins as G
O = os.path.expanduser('~/work/neon-odyssey/packs/_source/origins/')
L = json.load(open(os.path.expanduser('~/work/build/v2/lines.json')))['handbook']
IX = json.load(open(os.path.expanduser('~/work/build/v2/items_index.json')))
SK = dict(G.SKILL, computers='cmp', technology='tec')
log = {'feat_upd': [], 'feat_new': [], 'eq_missing': set()}
dump = lambda rel, d: yaml.safe_dump(d, open(O + rel, 'w'), allow_unicode=True, sort_keys=False, width=1e9)
# ---------- origin feats ----------
feats = []; cur = None; on = False; tab = False
for ln in L:
    if not 180 <= ln['p'] <= 185: continue
    k = ln.get('k'); t = ln.get('text', '').strip()
    if k == 'TAB': tab = True; continue
    if k == 'H_SECTION': on = t == 'ORIGIN FEATS'; continue
    if not on: continue
    if k == 'H_FEATURE': cur = {'name': t, 'pre': '', 'body': Item(t)}; feats.append(cur); tab = False; continue
    if cur is None: continue
    if k == 'META': cur['pre'] += (' ' if cur['pre'] else '') + t; continue
    if k in ('BODY', 'OTHER'): cur['body'].add(ln, tab); tab = False
FF = yaml.safe_load(open(O + 'origin-feats/adamant-origin.yml'))['folder']
fd = yaml.safe_load(open(O + 'origin-feats/_folder.yml')); fd['name'] = 'Origin Feats'; dump('origin-feats/_folder.yml', fd)
def trait(seed, title, grants=(), choices=(), repl=False):
    return {'_id': mkid(seed), 'type': 'Trait', 'configuration': {'mode': 'default', 'allowReplacements': repl, 'grants': list(grants), 'choices': [{'count': c, 'pool': p} for c, p in choices]}, 'value': {'chosen': []}, 'level': 0, 'title': title, 'hint': ''}
def spells(seed, lists):
    r = [f'class:{c}' for c in lists]
    return {mkid(seed + ':c'): {'_id': mkid(seed + ':c'), 'type': 'ItemChoice', 'level': 0, 'title': 'Two Cantrips', 'hint': '', 'value': {'added': {}, 'replaced': {}},
              'configuration': {'allowDrops': True, 'choices': {'0': {'count': 2, 'replacement': False}}, 'pool': [], 'restriction': {'list': r, 'level': '0'}, 'type': 'spell',
                                'spell': {'ability': ['int', 'wis', 'cha'], 'method': '', 'uses': {'max': '', 'per': '', 'requireSlot': False}, 'prepared': 0}}},
            mkid(seed + ':1'): {'_id': mkid(seed + ':1'), 'type': 'ItemChoice', 'level': 0, 'title': 'Level 1 Spell', 'hint': '', 'value': {'added': {}, 'replaced': {}},
              'configuration': {'allowDrops': True, 'choices': {'0': {'count': 1, 'replacement': False}}, 'pool': [], 'restriction': {'list': r, 'level': '1'}, 'type': 'spell',
                                'spell': {'ability': ['int', 'wis', 'cha'], 'method': 'spell', 'uses': {'max': '1', 'per': 'lr', 'requireSlot': False}, 'prepared': 2}}}}
S = lambda *n: ['skills:' + SK[x] for x in n]
ADV = {'Cataloger': [('Basic Catalog Training', [], [(1, S('arcana', 'computers', 'history', 'investigation', 'medicine', 'nature', 'religion', 'technology'))])],
  'Compelling Artist': [('Tool Proficiency', ['tool:art:painter'], [])], 'Hardened Mechanic': [('On-the-Job Training', [], [(1, ['tool:art:*', 'tool:vehicle:*'])])],
  'High-Stakes Negotiator': [('Communication is Key', [], [(2, ['languages:*'])])], 'Influential': [('Skill Proficiencies', [], [(2, S('deception', 'intimidation', 'perception', 'performance'))])],
  'Rigorous Study': [('Conditioned Mind', [], [(1, S('arcana', 'history', 'investigation', 'medicine', 'nature', 'religion'))])], 'Sleuth': [('Close Read', S('insight'), [])],
  'Telekinetic Talent': [('Telekinetic Boost', [], [(1, S('acrobatics', 'athletics'))])], 'Telepathic Talent': [('Telepathic Intuition', [], [(1, S('deception', 'insight', 'intimidation', 'persuasion'))])],
  'Space Jockey': [('Starship Familiarity', [], [(1, ['tool:vehicle:space'])])]}
SPL = {'Mystic Initiate': ['cryptist', 'oracle', 'primalist'], 'Hypertech Initiate': ['gridrunner', 'machinist']}
EFF = {'Trailblazer': [('system.attributes.movement.walk', 'add', '5')], 'Sharp Watcher': [('system.attributes.init.bonus', 'add', '@prof')]}
FU = {}
for f in feats:
    name = re.sub(r'\s*✦$', '', f['name']); fn = f'origin-feats/{ident(name)}.yml'
    pre = re.search(r'Prerequisite:\s*(.*?)\)?$', f['pre']); pre = pre.group(1) if pre else ''
    html = f'<p><em>{f["pre"]}</em></p>' + f['body'].html()
    if os.path.exists(O + fn):
        d = yaml.safe_load(open(O + fn)); d['system']['description']['value'] = html; d['system']['requirements'] = pre; log['feat_upd'].append(name)
    else:
        d = G.feat(name, html, f['body'].text(), seed='ofeat:' + name, typ='feat', subtype='origin', req=pre, img='icons/magic/symbols/star-yellow.webp', folder=FF); log['feat_new'].append(name)
        adv = {}
        for i, (title, g, ch) in enumerate(ADV.get(name, [])): a = trait(f'ofeat:{name}:t{i}', title, g, ch); adv[a['_id']] = a
        if name in SPL: adv.update(spells('ofeat:' + name, SPL[name])); d['system']['prerequisites']['repeatable'] = True
        d['system']['advancement'] = adv
        if name in EFF:
            eid = mkid(f'ofeat:{name}:e')
            d['effects'] = [{'_id': eid, 'name': name, 'img': d['img'], 'type': 'base', 'transfer': True, 'disabled': False, 'statuses': [], 'description': '', 'tint': '#ffffff', 'sort': 0, 'flags': {},
              'origin': None, 'start': None, 'showIcon': 1, 'folder': None, 'duration': {'value': None, 'units': 'seconds', 'expiry': None, 'expired': False},
              'system': {'changes': [{'key': k, 'type': t, 'value': v, 'priority': None, 'phase': 'initial', '_id': mkid(f'{eid}:{k}')} for k, t, v in EFF[name]]}, '_key': f'!items.effects!{d["_id"]}.{eid}'}]
    dump(fn, d) if os.path.exists(O + fn) else write('origins', fn, d)
    FU[name] = uuid('origins', d['_id'])
# ---------- backgrounds ----------
TOOLS = {'bypass tools': 'tool:bypass', 'forger’s kit': 'tool:forg', "forger's kit": 'tool:forg', 'infiltrator’s kit': 'tool:disg', 'pharma kit': 'tool:herb', 'navigation tools': 'tool:navg',
  'engineer’s tools': 'tool:art:engineer', 'mechanic’s tools': 'tool:art:mechanic', 'electronics tools': 'tool:art:electronics', 'spiking deck': 'tool:spiking',
  'crafter’s tools': 'tool:art:*', 'game set': 'tool:game:*', 'musician’s instrument': 'tool:music:*'}
ALIAS = {'Designer Clothes': 'Clothes, Designer', 'Trekking Clothes': 'Clothes, Streetwear', 'Personal Communicator': 'Communicator, Personal', 'Power Cells': 'Power Cell',
  'Smoke Grenade': 'Explosives', 'Smoke Grenades': 'Explosives', 'Belt Packs': 'Belt Pack', 'Bottles': 'Bottle', 'Ration Pouches': 'Ration Pouch', 'Med Pack': 'Med Pack', 'Repair Parts': 'Repair Parts'}
def item_uuid(n):
    n = ALIAS.get(n, n); c = IX.get(n) or IX.get(n.rstrip('s'))
    if not c: return None
    c = sorted(c, key=lambda e: 'pack-contents' in e[2]); return f'Compendium.neon-odyssey.items.Item.{c[0][0]}'
bgs = []; cur = None
for ln in L:
    if not 156 <= ln['p'] <= 179: continue
    k = ln.get('k'); t = ln.get('text', '').strip()
    if k == 'H_SECTION':
        if cur and cur['name'] == t.title(): continue
        cur = {'name': t.title(), 'meta': {}, 'body': Item(t), '_l': None}; bgs.append(cur); continue
    if cur is None or k == 'STAT': continue
    if k == 'SPELLMETA':
        m = re.match(r'^(Feat|Skill Proficiencies|Tool Proficiency|Equipment):\s*(.*)$', t)
        if m: cur['_l'] = m.group(1); cur['meta'][cur['_l']] = m.group(2)
        else: cur['meta'][cur['_l']] += ' ' + t
        continue
    if k == 'H_FEATURE': cur['body'].add({**ln, 'parts': [['b', t]], 'k': 'BODY'}, True); continue
    if k in ('BODY', 'OTHER', 'TABLE', 'SIDEBAR'): cur['body'].add(ln, k != 'BODY')
FB = yaml.safe_load(open(O + 'backgrounds/outrunner.yml'))['folder']
allsk = ['skills:' + v for v in G.SKILL.values()] + ['skills:cmp', 'skills:tec']
for b in bgs:
    m = {k: re.sub(r'\s+', ' ', v).strip() for k, v in b['meta'].items()}; seed = 'bg2:' + b['name']; adv = {}
    def put(a): adv[a['_id']] = a
    put({'_id': mkid(seed + ':asi'), 'type': 'AbilityScoreImprovement', 'configuration': {'cap': 2, 'fixed': {k: 0 for k in ('str', 'dex', 'con', 'int', 'wis', 'cha')}, 'locked': [], 'points': 3}, 'value': {}, 'level': 0,
         'title': 'Background Ability Score Improvement', 'hint': '+2 to one ability score and +1 to another, or +1 to three ability scores.'})
    sk = m['Skill Proficiencies']; names = [SK[x.strip().lower()] for x in re.split(r',\s*|\s+or\s+|\s+and\s+', re.sub(r'^Choose two from\s*', '', sk)) if x.strip().lower() in SK]
    put(trait(seed + ':sk', 'Skill Proficiencies', [] if sk.startswith('Choose') else ['skills:' + n for n in names], [(2, ['skills:' + n for n in names])] if sk.startswith('Choose') else []))
    put(trait(seed + ':tech', 'Computers or Technology', [], [(1, ['skills:cmp', 'skills:tec'])], True))
    tl = m['Tool Proficiency'].lower(); tk = sorted({v for k, v in TOOLS.items() if k in tl})
    if 'related to your' in tl or not tk: tk = ['tool:*']
    put(trait(seed + ':tool', 'Tool Proficiency', tk if len(tk) == 1 and '*' not in tk[0] else [], [] if len(tk) == 1 and '*' not in tk[0] else [(1, tk)]))
    put(trait(seed + ':veh', 'Vehicle Proficiencies', [], [(2, ['tool:vehicle:*'])]))
    put(trait(seed + ':lang', 'Languages', ['languages:standard:common'], [(2, ['languages:*'])]))
    fl = [n for n in FU if n in m['Feat']]
    if len(fl) == 1: put({'_id': mkid(seed + ':feat'), 'type': 'ItemGrant', 'configuration': {'items': [{'uuid': FU[fl[0]], 'optional': False, 'sort': 0}], 'optional': False, 'spell': None}, 'value': {}, 'level': 0, 'title': 'Background Feat', 'hint': m['Feat']})
    else: put({'_id': mkid(seed + ':feat'), 'type': 'ItemChoice', 'configuration': {'choices': {'0': {'count': 1, 'replacement': False}}, 'allowDrops': False, 'type': 'feat', 'pool': [{'uuid': FU[n]} for n in fl], 'restriction': {'type': 'feat', 'subtype': 'origin', 'list': []}}, 'value': {}, 'level': 0, 'title': 'Background Feat', 'hint': m['Feat']})
    eq = []; grp = mkid(seed + ':eqA'); eq.append({'_id': grp, 'type': 'AND', 'group': '', 'sort': 100000, 'requiresProficiency': False})
    a = re.search(r'\(A\)\s*(.*?);\s*or\s*\(B\)', m.get('Equipment', '') + '; or (B)')
    for i, part in enumerate(re.split(r',\s*(?![^()]*\))', a.group(1) if a else '')):
        part = part.strip(); s = (i + 1) * 1000 + 100000
        if part.startswith('$'): eq.append({'_id': mkid(f'{seed}:eq:{i}'), 'type': 'currency', 'key': 'gn', 'count': int(part[1:].replace(',', '')), 'group': grp, 'sort': s, 'requiresProficiency': False}); continue
        if 'same as above' in part or part.lower().startswith('one tool'): continue
        cm = re.match(r'^(\d+)\s+(.*)$', part); cnt = int(cm.group(1)) if cm else None; nm = re.sub(r'\s*\(.*?\)', '', cm.group(2) if cm else part).strip()
        u = item_uuid(nm)
        if u: eq.append({'_id': mkid(f'{seed}:eq:{i}'), 'type': 'linked', 'key': u, 'count': cnt, 'group': grp, 'sort': s, 'requiresProficiency': False})
        else: log['eq_missing'].add(nm)
    ul = ''.join(f'<li><p><strong>{k}:</strong> {v}</p></li>' for k, v in m.items())
    desc = b['body'].html().replace('</p>', '</p>', 1); i = desc.find('</p>') + 4 if desc.count('</p>') else 0
    ul = f'<ul><li><p><strong>Ability Scores:</strong> +2 to one and +1 to another, or +1 to three</p></li>{ul}<li><p><strong>Also:</strong> Computers or Technology, 2 Vehicle Proficiencies, Common and 2 other languages</p></li></ul>'
    write('origins', f'backgrounds/{ident(b["name"])}.yml', {'_id': mkid(seed), 'name': b['name'], 'type': 'background', 'img': 'icons/sundries/documents/document-sealed-signatures-red.webp',
      'system': {'description': {'value': desc[:i] + ul + desc[i:], 'chat': ''}, 'source': dict(SRC_HB), 'startingEquipment': eq, 'identifier': ident(b['name']), 'advancement': adv, 'wealth': '2500'},
      'effects': [], 'folder': FB, 'sort': 0})
ob = yaml.safe_load(open(O + 'backgrounds/outrunner.yml'))
for a in ob['system']['advancement'].values():
    if a['type'] == 'ItemChoice':
        a['configuration']['pool'] = [{'uuid': u} for u in FU.values()] + [p for p in a['configuration']['pool'] if 'dnd5e.feats24' in p['uuid']]
        a['hint'] = 'Choose an Origin feat (feats with a homeworld prerequisite require a matching homeworld).'
dump('backgrounds/outrunner.yml', ob)
print(len(feats), 'feats', len(log['feat_new']), 'new', len(bgs), 'backgrounds:', [b['name'] for b in bgs]); print('missing equipment:', sorted(log['eq_missing']))
