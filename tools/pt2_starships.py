"""Playtest 2 starships: 8 player ships + 24 enemy ships as vehicle actors (run from ~/work/build, PYTHONPATH=tools)."""
import os, re, json, copy, yaml, glob, sys; sys.path.insert(0, '.')
import pymupdf, gen_bestiary as gb
from autoact import base_activity, mkid
from pt2_lib import P
from common import ident, SRC_HB
V = os.path.expanduser('~/work/neon-odyssey/packs/_source/bestiary/vehicles/')
SHIPS = json.load(open(os.path.expanduser('~/work/build/v2/ships_raw.json')))
T = yaml.safe_load(open(os.path.expanduser('~/work/build/v2/interceptor_pt1.yml')))
BASE = copy.deepcopy(next(i for i in T['items'] if i['name'] == 'Controls'))
MAN = copy.deepcopy(next(i for i in T['items'] if i['name'] == 'Starship Maneuvers'))
SZ = {'Tiny': 'tiny', 'Small': 'sm', 'Medium': 'med', 'Large': 'lg', 'Huge': 'huge', 'Gargantuan': 'grg'}
BOOK = {'handbook': "Neon Odyssey: Outrunner's Handbook", 'codex': 'Neon Odyssey: Cosmic Codex', 'overdrive': 'Neon Odyssey: Overdrive Expansion'}
PDF = {'handbook': 'Outrunners', 'codex': 'Cosmic_Codex', 'overdrive': 'Overdrive'}
OPTS = [('Boost Engines', 'special', 'When the ship moves: +1 hex of Speed per die (up to 3) until the end of the turn.'),
        ('Dampen Inertia', 'reaction', 'The pilot fails a vehicle Dexterity check or saving throw: add the die to the total.'),
        ('Isolate Signal', 'reaction', 'The ship or an ally on sensors fails an Int/Wis/Cha vehicle check or save: add the die.'),
        ('Jam Targeting', 'reaction', 'The ship or an ally on sensors is hit by an attack roll: subtract the die from the roll.'),
        ('Raise Shields', 'bonus', 'Roll any number of dice, adding the Constitution modifier to each: regain that many Shield Points.'),
        ('Target Lock', 'reaction', 'One of the ship\'s weapons misses: add the die to the attack roll.')]
def clean(t): return re.sub(r'\s+', ' ', t.replace('\t', ' ')).strip()
def item(aid, name, desc, acts=(), uses=None):
    it = copy.deepcopy(BASE); iid = mkid(f'pt2ship:{aid}:{name}'); k = 1
    while iid in SEEN: k += 1; iid = mkid(f'pt2ship:{aid}:{name}:{k}')
    SEEN.add(iid); it.update(_id=iid, name=name, _key=f'!actors.items!{aid}.{iid}', effects=[])
    s = it['system']; s['description'] = {'value': desc, 'chat': ''}; s['identifier'] = ident(name); s['activities'] = {}
    s['uses'] = uses or {'max': '', 'spent': 0, 'recovery': []}
    for a in acts: s['activities'][a['_id']] = a
    return it
def act(aid, typ, name, activation='action', cond=''):
    a = base_activity(typ, f'pt2ship:{aid}:{name}:{typ}', activation, name); a['activation']['condition'] = cond; a['consumption']['spellSlot'] = False; return a
def entries(body):
    out = []
    body = body.strip()
    for m in re.finditer(r'(?:^|(?<=[.)!:] ))([A-Z][\w’\'\- ]{1,40}?(?: \([^)]*\))?)\.(?= [A-Z])', body):
        if re.search(r'(?:\bdamage\b|^(?:Trigger|Response|Hit|Miss|Failure|Success|The|A|An|DC|Half|Its?|This|Each|If|When|On|Shield Points)\b)', m.group(1)): continue
        out.append((m.start(1), m.group(1)))
    return [(n, body[s + len(n) + 2:(out[i + 1][0] if i + 1 < len(out) else len(body))].strip()) for i, (s, n) in enumerate(out)]
log = []; SEEN = set()
def ship_class(c):
    m = re.search(r'(?:Tiny|Small|Medium|Large|Huge|Gargantuan) Starship(?: \(([^)]*)\))?', c)
    return (m.group(1) or '') if m else ''
COMP = {}
for sh0 in SHIPS:
    if sh0['book'] != 'handbook': continue
    c0 = clean(sh0['text']); cls0 = ship_class(c0).split(',')[-1].strip()
    COMP[cls0] = (sh0['name'], (re.search(r'Power Dice (\d+d\d+)', c0) or [None, None])[1], (lambda m: int(m.group(1)) if m else None)(re.search(r'Max Heat (\d+)', c0)))
STATION_KIND = {'Controls': 'controls', 'Operations': 'operations', 'Weapon': 'weapon', 'Sensors': 'sensors', 'Shields': 'shields', 'Communications': 'communication', 'Communication': 'communication', 'Engineering': 'engineering'}
# The PDF text puts each enemy ship's Crew Stations line in the previous ship's text, so match lines to ships by item names.
SEGS = []
for sh0 in SHIPS:
    c0 = clean(sh0['text'])
    for m0 in re.finditer(r'Crew Stations\. ', c0):
        seg0 = re.split(r' \d+ Neon ODyssey', c0[m0.end():m0.end() + 300])[0]
        SEGS.append(re.findall(r'(Controls|Weapon|Sensors|Shields|Communications?|Engineering|Operations)(?: \(([^)]*)\))?', seg0))
for sh in SHIPS:
    t = sh['text']; c = clean(t); name = sh['name']; aid = mkid('vehicle:' + name)
    if name == 'Interceptor': aid = T['_id']
    hdr = re.search(r'(Tiny|Small|Medium|Large|Huge|Gargantuan) Starship(?: \(([^)]*)\))?', c)
    g = lambda rx, d=None, f=int: (lambda m: f(m.group(1).replace(',', '')) if m else d)(re.search(rx, c))
    ac, sp, hp = g(r'AC (\d+)', 10), g(r'SP (\d+)', 0), g(r'HP (\d+)', 1)
    mt, fly = g(r'Mishap Threshold (\d+)', 0), g(r'Fly (\d+) hexes', 0)
    pdice = g(r'Power Dice (\d+d\d+)', None, str); heat = g(r'Max Heat (\d+)', None)
    cruise = g(r'Cruise ([\d,]+) mph', 0)
    cls = ship_class(c).split(',')[-1].strip(); comp = None
    if sh['book'] != 'handbook' and not pdice and not heat and cls in COMP:
        comp = COMP[cls][0]; pdice, heat = COMP[cls][1], COMP[cls][2]
    th = re.search(r'Threat ([\w/]+) \(([\d,]+)', c)
    ab = {k.lower(): int(v) for k, v in re.findall(r'\b(STR|DEX|CON|INT|WIS|CHA)\s+(\d+)', t.replace('\t', ' '))}
    A = copy.deepcopy(T); A.update(_id=aid, _key=f'!actors!{aid}', name=name); s = A['system']
    s['identifier'] = ident(name); s['traits']['size'] = SZ[hdr.group(1)]
    for k, v in ab.items(): s['abilities'][k]['value'] = v
    s['attributes']['ac'] = {'flat': ac, 'calc': 'flat', 'motionless': ''}
    s['attributes']['hp'].update(value=hp, max=hp, temp=sp, tempmax=0, mt=mt)
    mv = s['attributes']['movement']; mv['fly'] = fly * 500; mv['walk'] = 0; mv['speeds'] = {'fly': str(fly * 500)}
    if cruise: s['attributes']['travel']['speeds'] = {'air': cruise}
    s['details']['source'] = dict(SRC_HB, book=BOOK[sh['book']])
    sec = re.split(r'\b(Traits|Crew Stations|Actions|Bonus Actions|Reactions|Legendary Actions)\b(?= [A-Z])', c.split(' Crew ')[0] if False else c)
    stat = sec[0]; bio = ''
    s['details']['biography'] = {'value': f'<p><strong>{hdr.group(0)}</strong></p><p>{stat}</p>', 'public': ''}
    A.setdefault('flags', {})['neon-odyssey'] = {'vehicleClass': ident(hdr.group(2) or 'starship'), 'shieldMax': sp, 'hexSpeed': fly, 'powerDice': pdice, 'maxHeat': heat, 'crewPB': 0}
    nf = A['flags']['neon-odyssey']
    if th: nf.update(threat=th.group(1), points=int(th.group(2).replace(',', '')))
    if sh['book'] == 'handbook': nf.update(core=g(r'Core (\d+)', 1), coreType='Transport' if 'Transport' in cls else 'Starfighter')
    items = []; ST = {}; cur = None
    for i in range(1, len(sec) - 1, 2):
        kind, body = sec[i], re.sub(r'\s*\d+ Neon ODyssey Playtest 2.*$', '', sec[i + 1])
        for en, tx in entries(body):
            if kind == 'Crew Stations' and (re.match(r'(?:Controls|Operations)\b', en) or 'Requires' in en): cur = en.split(' (')[0]
            st = cur if kind == 'Crew Stations' else None
            desc = f'<p>{tx}</p>'; acts = []
            wb = re.search(r'(Ranged|Melee) Attack Roll: \+(\d+)', tx)
            wd = re.search(r'Hit: \d+ \((\d+)d(\d+)(?: ?\+ ?(\d+))?\) (\w+) damage', tx)
            wr = re.search(r'range (\d+)/(\d+) hexes', tx)
            w = wb and wd
            if w:
                a = act(aid, 'attack', en.split(' (')[0]); a['attack'] = {'ability': 'none', 'bonus': wb.group(2) + (' + @flags.neon-odyssey.crewPB' if 'crew’s PB' in tx[:80] else ''), 'flat': True,
                    'type': {'value': wb.group(1).lower(), 'classification': 'weapon'}, 'critical': {'threshold': None}}
                if wr: a['range'] = {'units': 'ft', 'value': str(int(wr.group(1)) * 500), 'long': str(int(wr.group(2)) * 500), 'override': True, 'special': f'{wr.group(1)}/{wr.group(2)} hexes'}
                else: a['range'] = {'units': 'spec', 'value': None, 'long': None, 'override': True, 'special': 'Missile: on entering the target\'s space' if 'missile' in tx.lower() else ''}
                a['damage'] = {'critical': {'bonus': ''}, 'includeBase': False, 'parts': [P(int(wd.group(1)), int(wd.group(2)), [wd.group(4).lower()], bonus=wd.group(3) or '')]}
                acts.append(a)
            elif kind == 'Reactions': acts.append(act(aid, 'utility', en, 'reaction', tx[:120]))
            elif kind == 'Bonus Actions': acts.append(act(aid, 'utility', en, 'bonus'))
            elif kind in ('Actions', 'Legendary Actions'): acts.append(act(aid, 'utility', en, 'legendary' if kind.startswith('Leg') else 'action'))
            items.append(item(aid, en.split(' (')[0] if w else en, desc, acts))
            if st: ST.setdefault(st, []).append(items[-1]['_id'])
    sh_desc = f'<p>Shield Points ({sp}) are tracked as Temporary Hit Points and absorb damage first.</p>'
    if not any(i['name'] == 'Shields' for i in items): items.append(item(aid, 'Shields', sh_desc))
    if pdice or heat:
        n, die = (pdice.split('d') if pdice else (str(heat), '6'))
        pd = item(aid, 'Power Dice', (f'<p><em>GM option (Cosmic Codex): Power Dice for player characters crewing this ship, from the comparable {comp}.</em></p>' if comp else '') + f'<p>{"Power Dice " + pdice if pdice else f"Mech: generates a Power Die (d{die}) per option use and gains 1 Heat each (Max Heat {heat})"}. '
                  'At the start of the ship\'s turn roll 1d6: on a 5 or 6 regain one expended die (automatic if none were spent since its last turn).</p>' + ''.join(f'<p><strong>{o}.</strong> {d}</p>' for o, _, d in OPTS),
                  uses={'max': n, 'spent': 0, 'recovery': []})
        for o, at, d in OPTS:
            a = act(aid, 'utility', o, at, d); a['roll'] = {'formula': f'1d{die}' + (' + @abilities.con.mod' if o == 'Raise Shields' else ''), 'name': o, 'prompt': False, 'visible': True}
            a['consumption']['targets'] = [{'type': 'itemUses', 'value': '1', 'target': '', 'scaling': {'mode': 'amount' if o in ('Boost Engines', 'Raise Shields') else '', 'formula': ''}}]
            pd['system']['activities'][a['_id']] = a
        items.append(pd)
    m = copy.deepcopy(MAN); m['_id'] = mkid(f'pt2ship:{aid}:maneuvers'); m['_key'] = f'!actors.items!{aid}.{m["_id"]}'; items.append(m)
    A['items'] = items; A['prototypeToken']['name'] = name
    byname = lambda nm: next((it for it in items if it['name'].lower().startswith(nm.lower().strip())), None)
    stations = []
    if ST:
        for nm, ids in ST.items():
            stations.append({'name': nm, 'kind': next((v for k, v in STATION_KIND.items() if nm.startswith(k)), 'weapon'), 'items': ids})
    else:
        names = lambda sg: [n.strip() for k, lst in sg for n in re.sub(r'^\d+; ', '', lst).split(',') if lst and lst != 'all']
        seg = next((sg for sg in SEGS if names(sg) and all(byname(n) for n in names(sg))), [])
        rest = None
        for k, lst in seg:
            n = re.match(r'(\d+); ', lst); lst = re.sub(r'^\d+; ', '', lst)
            ids = [it['_id'] for it in map(byname, lst.split(',')) if it] if lst and lst != 'all' else []
            nm = f'Weapon: {byname(lst.split(",")[0])["name"].split(" (")[0]}' if k == 'Weapon' else k
            for x in range(int(n.group(1)) if n else 1):
                stations.append({'name': nm + (f' {x + 1}' if n else ''), 'kind': STATION_KIND[k], 'items': list(ids)})
            if k == 'Controls': rest = stations[-1]
        if not any(x['kind'] == 'controls' for x in stations): rest = {'name': 'Controls', 'kind': 'controls', 'items': []}; stations.insert(0, rest)
        if rest is None: rest = next(x for x in stations if x['kind'] == 'controls')
        if True:
            used = {i for x in stations for i in x['items']}
            rest['items'] = rest['items'] + [it['_id'] for it in items if it['system']['activities'] and it['_id'] not in used and it['name'] not in ('Power Dice', 'Starship Maneuvers', 'Crew Stations')]
    ctl = next((x for x in stations if x['kind'] == 'controls'), None)
    if ctl is not None: ctl['items'].append(m['_id'])
    shi = next((it for it in items if it['name'] == 'Shields'), None)
    ops = next((x for x in stations if x['kind'] in ('operations', 'shields')), None)
    if shi and ops is not None and shi['_id'] not in ops['items']: ops['items'].append(shi['_id'])
    A['flags']['neon-odyssey']['stations'] = stations
    if sh['book'] != 'handbook': A['folder'] = mkid('folder:bestiary:enemy-starships'); A['prototypeToken']['disposition'] = -1
    img = f'modules/neon-odyssey/icons/vehicles/{ident(name)}.webp'
    if not os.path.exists(os.path.expanduser('~/work/neon-odyssey/icons/vehicles/' + ident(name) + '.webp')):
        gb.DOC = pymupdf.open(glob.glob(f'/home/ubuntu/attachments/*/{PDF[sh["book"]]}*Playtest_2.pdf')[0])
        try: a_img, a_tok = gb.art(sh['p'], name, 0)
        except Exception: a_img = a_tok = None
        if a_img: A['img'], A['prototypeToken']['texture']['src'] = a_img, a_tok
        else: A['img'] = A['prototypeToken']['texture']['src'] = 'modules/neon-odyssey/icons/vehicles/vehicle-token.webp'
    else: A['img'] = img
    yaml.safe_dump(A, open(V + ident(name) + '.yml', 'w'), sort_keys=False, allow_unicode=True, width=200)
    log.append((name, fly, ac, hp, sp, pdice or f'heat {heat}', len(items)))
fd = yaml.safe_load(open(V + '_folder.yml')); fid = mkid('folder:bestiary:enemy-starships')
fd.update(_id=fid, name='Enemy Starships', _key=f'!folders!{fid}', sort=6)
os.makedirs(V.replace('vehicles/', 'enemy-starships/'), exist_ok=True)
for f in glob.glob(V + '*.yml'):
    d = yaml.safe_load(open(f))
    if d.get('folder') == fid: os.replace(f, f.replace('/vehicles/', '/enemy-starships/'))
yaml.safe_dump(fd, open(V.replace('vehicles/', 'enemy-starships/') + '_folder.yml', 'w'), sort_keys=False, allow_unicode=True)
for l in log: print(l)
