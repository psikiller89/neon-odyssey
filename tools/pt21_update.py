"""Playtest 2 v0.2.1 update + bestiary stat-block cleanup. Run from tools/: python3 pt21_update.py"""
import sys, re, glob, os, copy, yaml
sys.path.insert(0, '.')
from autoact import mkid
SRC = os.path.abspath('../packs/_source')
def P(*a): return os.path.join(SRC, *a)
def load(p): return yaml.safe_load(open(p))
def save(d, p): yaml.safe_dump(d, open(p, 'w'), sort_keys=False, allow_unicode=True, width=200)
LOG = []
def log(*a): LOG.append(' '.join(str(x) for x in a))
DT = {'acid','bludgeoning','cold','fire','force','lightning','necrotic','piercing','poison','psychic','radiant','slashing','thunder'}
SMALL = {'of','the','and','or','to','in','a','an','on','at','by','for','with','from','into','per','vs'}
HEX = 500

# ---------- generic text cleanup (PDF page footers) ----------
FOOT1 = re.compile(r'\s*(?:\d+\s+)?(?:Neon ODyssey Playtest 2 v0\.2\.\d\s*)?avantris\.com/neon-survey(?:\s+[A-Z]{2}[A-Z’\'\- ]+[A-Z]\b.*?)?\s*(?=</p>|</h\d>|$)', re.S)
FOOT2 = re.compile(r'\s*(?:\d+\s+)?Neon ODyssey Playtest 2 v0\.2\.\d')
def clean_str(s):
    t = FOOT2.sub('', FOOT1.sub('', s))
    t = t.replace('<h4>v0.2.0</h4>', '').replace('<p></p>', '')
    return t
def walk(o):
    if isinstance(o, dict): return {k: walk(v) for k, v in o.items()}
    if isinstance(o, list): return [walk(v) for v in o]
    if isinstance(o, str): return clean_str(o)
    return o

# ---------- damage / activity helpers ----------
def plain(h): return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h)).strip()
def part(n, d, b, types, formula=''):
    return {'number': n, 'denomination': d, 'bonus': b, 'types': types,
            'custom': {'enabled': bool(formula), 'formula': formula}, 'scaling': {'mode': '', 'number': None, 'formula': ''}}
DICE = re.compile(r'(\d+)d(\d+)(?:\s*([+−-])\s*(\d+))?\)?((?:(?!\d+d\d+).){0,160}?)\bdamage', re.S)
def parse_parts(seg):
    out = []
    for m in DICE.finditer(seg):
        mid = m.group(5)
        types = [w.lower() for w in re.findall(r'[A-Za-z]+', mid) if w.lower() in DT]
        if not types and re.search(r'Shield Points|Hit Points', mid): continue
        b = (('-' if m.group(3) in '−-' else '') + m.group(4)) if m.group(4) else ''
        out.append(part(int(m.group(1)), int(m.group(2)), b, list(dict.fromkeys(types))))
    if not out:
        for m in re.finditer(r'takes (\d+) (\w+) damage', seg):
            if m.group(2).lower() in DT: out.append(part(None, None, '', [m.group(2).lower()], m.group(1)))
    return out
def hit_seg(t):
    i = t.find('Hit:')
    if i < 0: return ''
    j = re.search(r'\b(Miss:|Failure:|Success:)', t[i:])
    return t[i:i + j.start()] if j else t[i:]
def fail_seg(t):
    i = t.find('Failure:')
    if i < 0: return ''
    j = re.search(r'\bSuccess:', t[i:])
    return t[i:i + j.start()] if j else t[i:]
ATK = re.compile(r'(Melee or Ranged|Melee|Ranged) Attack Roll: (?:\+(\d+)|[Bb]onus equals)')
def base_act(aid, typ, act):
    return {'_id': aid, 'type': typ, 'name': '', 'activation': {'type': act or 'action', 'value': None, 'condition': '', 'override': False},
            'consumption': {'targets': [], 'scaling': {'allowed': False, 'max': ''}, 'spellSlot': True}, 'description': {'chatFlavor': ''},
            'duration': {'units': 'inst', 'concentration': False, 'override': False}, 'effects': [],
            'target': {'template': {'contiguous': False, 'units': 'ft', 'type': ''}, 'affects': {'choice': False, 'count': '', 'type': ''}, 'prompt': True, 'override': False},
            'uses': {'spent': 0, 'recovery': [], 'max': ''}, 'sort': 0}
def attack_act(aid, t, act, uses_item=False):
    m = ATK.search(t)
    a = base_act(aid, 'attack', act)
    kind = 'ranged' if m.group(1) == 'Ranged' else 'melee'
    a['attack'] = {'ability': 'none' if m.group(2) else '', 'bonus': m.group(2) or '', 'critical': {'threshold': None}, 'flat': bool(m.group(2)),
                   'type': {'value': kind, 'classification': 'weapon'}}
    a['damage'] = {'critical': {'bonus': ''}, 'includeBase': False, 'parts': parse_parts(hit_seg(t))}
    hx = re.search(r'(?:range|reach) (\d+)(?:/(\d+))? hex', t)
    rng = re.search(r'range (\d+)(?:/(\d+))? ft', t); reach = re.search(r'reach (\d+) ft', t)
    if hx: a['range'] = {'override': True, 'units': 'ft', 'value': str(int(hx.group(1)) * HEX), 'long': str(int(hx.group(2)) * HEX) if hx.group(2) else None,
                         'special': hx.group(0).split(' ', 1)[1]}
    elif kind == 'ranged' and rng: a['range'] = {'override': True, 'units': 'ft', 'value': rng.group(1), 'long': rng.group(2), 'special': ''}
    else: a['range'] = {'override': True, 'units': 'ft', 'value': reach.group(1) if reach else (rng.group(1) if rng else '5'), 'long': None, 'special': ''}
    a['target']['affects'] = {'choice': False, 'count': '1', 'type': 'creature'}
    if uses_item: a['consumption']['targets'] = [{'type': 'itemUses', 'value': '1', 'target': '', 'scaling': {}}]
    return a
ABIL = {'strength': 'str', 'dexterity': 'dex', 'constitution': 'con', 'intelligence': 'int', 'wisdom': 'wis', 'charisma': 'cha'}
def save_act(aid, t, act, uses_item=False):
    m = re.search(r'(Strength|Dexterity|Constitution|Intelligence|Wisdom|Charisma) Saving Throw: DC (\d+)', t)
    a = base_act(aid, 'save', act)
    a['save'] = {'ability': [ABIL[m.group(1).lower()]], 'dc': {'calculation': '', 'formula': m.group(2)}}
    a['damage'] = {'onSave': 'half' if re.search(r'Success:\s*Half', t) else 'none', 'parts': parse_parts(fail_seg(t))}
    a['range'] = {'override': False, 'units': 'self', 'special': ''}
    if uses_item: a['consumption']['targets'] = [{'type': 'itemUses', 'value': '1', 'target': '', 'scaling': {}}]
    return a

def fix_item_acts(it, ship_or_crew_ok=True):
    """Fill missing attack/save automation from the item's own text. Returns list of change tags."""
    s = it['system']; t = plain(s['description']['value']); acts = s.get('activities') or {}
    tags = []
    act = (s.get('activation') or {}).get('type') or ''
    real = [a for a in acts.values() if a['type'] != 'utility']
    for a in acts.values():
        if a['type'] == 'attack':
            parts = a.get('damage', {}).get('parts') or []
            new = parse_parts(hit_seg(t))
            if not parts and new: a.setdefault('damage', {'critical': {'bonus': ''}, 'includeBase': False})['parts'] = new; tags.append('atk-dmg')
            elif parts and any(not p.get('types') for p in parts) and len(new) == len(parts):
                for p, q in zip(parts, new):
                    if not p.get('types'): p['types'] = q['types']
                tags.append('atk-types')
        if a['type'] == 'save' and not (a.get('damage') or {}).get('parts'):
            new = parse_parts(fail_seg(t))
            if new:
                a['damage'] = {'onSave': 'half' if re.search(r'Success:\s*Half', t) else 'none', 'parts': new}; tags.append('save-dmg')
    if not real and (act or ATK.search(t)):
        act = act or 'action'
        has_uses = bool(str((s.get('uses') or {}).get('max') or ''))
        aid = next(iter(acts), None) or mkid(it['_id'] + ':pt21')
        if ATK.search(t) and 'crew’s PB' not in t:
            s['activities'] = {aid: attack_act(aid, t, act, has_uses)}; tags.append('util->attack')
        elif re.search(r'Saving Throw: DC \d+', t) and not ATK.search(t):
            s['activities'] = {aid: save_act(aid, t, act, has_uses)}; tags.append('util->save')
    return tags

def is_fragment(name):
    base = re.sub(r'\s*\(.*?\)', '', name)
    if re.match(r'^(DC \d|\d|[a-z])', base): return True
    return any(w[0].islower() and w not in SMALL for w in re.findall(r"[\w’'-]+", base))
SPLIT = re.compile(r'^([A-Z][\w’\'\- ]+?)\.\s+(.+)$', re.S)
def inner(h): return re.sub(r'^\s*<p>|</p>\s*$', '', h or '')

def fix_actor(d, fname):
    items = d.get('items') or []
    kept = []
    for it in items:
        m = SPLIT.match(it['name'])
        if m:
            old = inner(it['system']['description']['value'])
            it['name'] = m.group(1).strip(); it['system']['identifier'] = re.sub(r'[^a-z0-9]+', '-', it['name'].lower()).strip('-')
            it['system']['description']['value'] = f"<p>{m.group(2).strip()}{(' ' + old) if old.strip() else ''}</p>"
            log('split-name', fname, it['name'])
        if kept and is_fragment(it['name']):
            p = kept[-1]
            ftxt = inner(it['system']['description']['value']).strip()
            ptxt = p['system']['description']['value']
            add = it['name'] + ('. ' + ftxt if ftxt else '.')
            p['system']['description']['value'] = re.sub(r'</p>\s*$', '', ptxt) + ' ' + add + ('</p>' if ptxt.rstrip().endswith('</p>') else '')
            preal = [a for a in (p['system'].get('activities') or {}).values() if a['type'] != 'utility']
            freal = {k: a for k, a in (it['system'].get('activities') or {}).items() if a['type'] != 'utility'}
            if not preal and freal: p['system']['activities'] = freal
            for e in it.get('effects') or []:
                e['_key'] = e.get('_key', '').replace(it['_id'], p['_id']); p.setdefault('effects', []).append(e)
            log('merge', fname, repr(it['name']), '->', p['name'])
            continue
        kept.append(it)
    d['items'] = kept
    for it in kept:
        for tag in fix_item_acts(it): log(tag, fname, it['name'])

def bestiary_cleanup():
    for f in sorted(glob.glob(P('bestiary', '**', '*.yml'), recursive=True)):
        if f.endswith('_folder.yml'): continue
        d = load(f)
        if d.get('items'): fix_actor(d, os.path.relpath(f, SRC)); save(d, f)

def footer_cleanup():
    n = 0
    for f in sorted(glob.glob(P('**', '*.yml'), recursive=True)):
        raw = open(f).read()
        if 'avantris.com' not in raw and 'Playtest 2 v0.2' not in raw and '<h4>v0.2.0</h4>' not in raw: continue
        d = load(f); d2 = walk(d)
        if d2 != d: save(d2, f); n += 1
    log('footer-cleaned-files', n)

# ---------- v0.2.1 content ----------
def edit(path, fn):
    p = P(path); d = load(p); fn(d); save(d, p)
def rep(s, a, b, where):
    if a not in s: log('!! MISSING', where, a[:70]); return s
    return s.replace(a, b)
def desc_rep(path, a, b):
    def f(d): d['system']['description']['value'] = rep(d['system']['description']['value'], a, b, path)
    edit(path, f)
def find_item(d, name): return next(i for i in d['items'] if i['name'] == name)

BOOK_EQ = None
def class_equipment():
    hb = re.sub(r'\s+', ' ', open(glob.glob('/home/ubuntu/work/v021/Outrunners_Handbook_v0.2.1*.txt')[0]).read())
    eq = [m.group(1) for m in re.finditer(r'Starting Equipment (Choose .*?\$[\d,]+) (?=[A-Z][a-z])', hb)]
    classes = ['cryptist', 'disciple', 'enforcer', 'esper', 'gridrunner', 'icon', 'juggernaut', 'machinist', 'oracle', 'primalist', 'scoundrel', 'soldier', 'tracer']
    assert len(eq) == 13, len(eq)
    money = {'disciple': [760], 'enforcer': [250], 'esper': [760], 'juggernaut': [500], 'primalist': [110], 'scoundrel': [850], 'tracer': [510]}
    for c, book in zip(classes, eq):
        p = P('classes', c, c + '.yml'); d = load(p)
        head, body = book.split(': ', 1)
        pat = re.compile(r'Choose A(?:, B,)? or [BC]:(</em>)? \(A\).*?or \([BCD]\) \$[\d,]+')
        desc = d['system']['description']['value']
        new, n = pat.subn(lambda m: head + ':' + (m.group(1) or '') + ' ' + body, desc)
        if n == 0: log('!! no equipment text', c)
        d['system']['description']['value'] = new
        se = d['system']['startingEquipment']
        cur = [e for e in se if e.get('type') == 'currency']
        if c in money:
            cur[0]['count'] = money[c][0]
        if c in ('cryptist', 'scoundrel'):
            for e in se:
                if e.get('key', '').endswith('PT2cicmwDV82e1PY'): e['count'] = 25
        if c == 'soldier' and len(cur) == 3:
            cur[0]['count'] = 190; cur[1]['count'] = 160
            orid = next(e['_id'] for e in se if e['type'] == 'OR')
            a_end = max(e['sort'] for e in se if e.get('group') == cur[0]['group'])
            gid = mkid('pt21:soldier:B'); entries = [{'_id': gid, 'type': 'AND', 'group': orid, 'requiresProficiency': False, 'sort': a_end + 1000}]
            kit = [('1WkfdQsWuMpndXNN', None), ('D3KxwO265LaqvvXX', None), ('kZpSkF1JlLtouNpt', None), ('cBfDJQNbmxsLuMZn', None),
                   ('IJ8CIaubiNze928U', 2), ('RIcLjliNizqL39oE', 20), ('mLKj3oXtb6ljMqyz', 2), ('3XAIc6y4pYahQGLN', None)]
            for k, (iid, cnt) in enumerate(kit):
                entries.append({'_id': mkid(f'pt21:soldier:B:{k}'), 'type': 'linked', 'key': f'Compendium.neon-odyssey.items.Item.{iid}', 'count': cnt,
                                'group': gid, 'requiresProficiency': False, 'sort': a_end + 2000 + k * 1000})
            entries.append({'_id': mkid('pt21:soldier:B:gn'), 'type': 'currency', 'key': 'gn', 'count': 640, 'group': gid, 'requiresProficiency': False,
                            'sort': a_end + 2000 + len(kit) * 1000})
            idx = max(i for i, e in enumerate(se) if e.get('group') == cur[0]['group']) + 1
            se[idx:idx] = entries
        save(d, p); log('equipment', c, head)

def rules():
    def f(d):
        for pg in d['pages']:
            t = (pg.get('text') or {}).get('content')
            if not t: continue
            n = pg['name']
            R = [
                ('A vehicle’s class, which is also the proficiency used to operate it, is listed as a tag after its size category entry.',
                 'A vehicle’s class is also the proficiency used to operate it, and is listed as a tag after its size category entry.'),
                ('can add its Proficiency Bonus to any D20 Tests it makes using the vehicle or its systems. If that creature also has proficiency in a skill the task requires, it makes the check with Advantage.',
                 'can add its Proficiency Bonus to any vehicle D20 Tests it makes using the vehicle’s ability scores. If that creature also has proficiency in a required skill, the check has Advantage.'),
                ('or tow beyond personal gear carried by passengers.', 'or tow beyond gear carried by crew or passengers.'),
                ('can ride in the vehicle comfortably—along', 'can ride in the vehicle comfortably in addition to its crew—along'),
                ('ThreeQuarters', 'Three-Quarters'),
                ('(usually Mechanic’s Tools or Engineer’s Tools)', '(usually Engineer’s Tools or Mechanic’s Tools)'),
                ('make an ability check using appropriate tools, determined by the mishap (see the appropriate mishaps table), with',
                 'make an ability check determined by the mishap (see the appropriate mishaps table) using Mechanic’s Tools or Engineer’s Tools and the Technology skill, with'),
                ('equals or exceeds its Damage Threshold. For example, if a ship has a Damage Threshold of 20,', 'equals or exceeds its Hit Point maximum. For example, if a ship has a Hit Point maximum of 20,'),
                ('since 24 exceeds its Damage Threshold.', 'since 24 exceeds its Hit Point maximum.'),
                ('using Engineer’s Tools or Mechanic’s Tools against the DC listed for the flaw', 'using Engineer’s Tools or Mechanic’s Tools and the Technology skill against the DC listed for the flaw'),
                ('regular tuning, upkeep, and fueling', 'regular tuning, upkeep, rearming non-warhead weapons, and fueling'),
                ('ending one hex behind its starting position', 'ending two hexes behind its starting position'),
                ('Gain proficiency in your choice of the Computers or Technology Skill', 'Gain proficiency in the Computers or Technology skill'),
                ('Gain 2 Vehicle Proficiencies (see', 'Gain proficiency with 2 vehicle classes (see'),
                ('(even if you choose a Background from the Basic Rules)', '(replacing the ability scores granted by a Background from the Basic Rules if you used one)'),
            ]
            for a, b in R:
                if a in t: t = t.replace(a, b); log('rules', n, b[:50])
            t2 = re.sub(r'(<h3>Crew And Stations</h3>)<p>A vehicle doesn’t take actions.*?</p>', r'\1<p>The Crew entry lists the minimum number of creatures required to operate a vehicle, and the maximum that can. Crew occupy stations and use their turns to operate the vehicle’s systems. Options listed in the Crew Stations section of a vehicle stat block usually require an action to perform. Some vehicles have Bonus Actions or Reactions crew can use as specified, such as a Racing Bike’s Agile Dodge.</p>', t, flags=re.S)
            if t2 != t: log('rules', n, 'crew and stations'); t = t2
            t2 = re.sub(r'<p>Stat blocks for ground vehicles, and flying vehicles.*?including falling\.</h4>',
                        '<p>Stat blocks for ground vehicles and flying vehicles with a Speed expressed in feet are presented here.</p>'
                        '<p>Versions of usually ground-based vehicles such as Speeders with Fly Speeds exist. They have a Fly Speed equal to their Speed, and cost fifty percent more.</p>'
                        '<p>Hovering versions of these vehicles cost ten percent more than their wheeled counterparts and have the following trait:</p>'
                        '<p><strong>Hovering.</strong> The vehicle levitates 2 feet off the ground on hover coils instead of wheels, treads, or other ground-based drive components. It ignores effects on the ground if it completely clears any area or range of those effects, such as contact-activated land mines or magically manipulated ground. It otherwise operates as a wheeled vehicle and must follow the contours of the ground, including falling.</p>', t, flags=re.S)
            if t2 != t: log('rules', n, 'hovering'); t = t2
            pg['text']['content'] = t
    edit('rules/neon-odyssey-rules.yml', f)

def species_and_features():
    edit('origins/species/benthos.yml', lambda d: d['system'].__setitem__('type', {**d['system']['type'], 'value': 'aberration'}))
    desc_rep('origins/species-traits/anitron/integrated-tech.yml',
             'You have a built-in compartment that conceals a weapon, a tool, a Shield, or a piece of outrunning gear of your choice.',
             'You have a built-in compartment that can conceal an item. With 1 minute of work, you can install or remove a weapon with the Light property, a tool, a Shield, or a piece of outrunning gear in the compartment.')
    desc_rep('origins/species-traits/anitron/integrated-tech.yml', 'must weight 8 lb. or less, and a weapon must have the Light property.', 'must weight 8 lb. or less.')
    desc_rep('origins/species-traits/oozoid/amphibious.yml', 'air and wather, and you have a Swim Speed equal to your Speed</p>', 'air and water, and you have a Swim Speed equal to your Speed.</p>')
    desc_rep('origins/species-traits/oculok/stonebreaking-tail.yml', 'You have your a spike', 'You have a spike')
    desc_rep('origins/species-traits/poggle/dealers-favor.yml', 'have an number of Luck Dice', 'have a number of Luck Dice')
    desc_rep('features/icon/holostar/dazzling-display-6.yml', 'within 60 feet of your it,', 'within 60 feet of it,')
    desc_rep('features/enforcer/arbiter/aspect-of-balance-3.yml', '(minimum of 1) and can’t regain Hit Points', '(minimum of 1) and the target can’t regain Hit Points')
    def nova(d):
        d['system']['range'] = {'value': '', 'units': 'self', 'special': ''}
        for a in d['system']['activities'].values():
            if 'range' in a: a['range'] = {'override': False, 'units': 'self', 'special': ''}
    edit('spells/level-0/cosmic-nova.yml', nova)
    def pack(d):
        d['system']['price']['value'] = 690
        d['system']['description']['value'] = d['system']['description']['value'].replace('$720', '$690')
    edit('items/gear/outrunners-pack.yml', pack)

def bestiary_content():
    def spy(d):
        if any(i['name'] == 'Cloaking' for i in d['items']): return
        aid = d['_id']; iid = mkid('pt21:spy-drone:cloaking'); eid = mkid('pt21:spy-drone:cloaking:eff')
        tmpl = d['items'][0]
        it = copy.deepcopy(tmpl)
        it.update({'_id': iid, 'name': 'Cloaking', '_key': f'!actors.items!{aid}.{iid}', 'sort': 0})
        it['system'].update({'description': {'value': "<p>The drone has Advantage on Dexterity (Stealth) checks and can take the Hide action in a Lightly Obscured area, even if it is in an enemy's line of sight. If it takes damage, this trait doesn't function until the end of its next turn.</p><p><em>Foundry: disable the Cloaking effect on the drone when it takes damage, and enable it again at the end of its next turn.</em></p>", 'chat': ''},
                             'activities': {}, 'identifier': 'cloaking', 'uses': {'max': '', 'spent': 0, 'recovery': []}})
        it['system']['activation'] = {'type': '', 'value': None, 'condition': ''}
        it['effects'] = [{'_id': eid, 'name': 'Cloaking', 'img': 'icons/svg/invisible.svg', 'type': 'base', 'system': {'changes': []},
                          'changes': [{'key': 'system.skills.ste.roll.mode', 'mode': 2, 'value': '1', 'priority': None}],
                          'disabled': False, 'transfer': True, 'duration': {'value': None, 'units': 'seconds', 'expiry': None, 'expired': False},
                          'description': '<p>Advantage on Dexterity (Stealth) checks.</p>', 'tint': '#ffffff', 'statuses': [], 'sort': 0, 'flags': {}, 'origin': None,
                          'start': None, 'showIcon': 1, 'folder': None, '_stats': tmpl.get('_stats'), '_key': f'!actors.items.effects!{aid}.{iid}.{eid}'}]
        d['items'].insert(0, it)
    edit('bestiary/creatures/spy-drone.yml', spy)
    def bio(path, a, b):
        def f(d): d['system']['details']['biography']['value'] = rep(d['system']['details']['biography']['value'], a, b, path)
        edit(path, f)
    bio('bestiary/creatures/chatterling.yml', 'Habitat: Cacophony;', 'Habitat: Planar (Cacophony);')
    bio('bestiary/creatures/starry-guide.yml', 'Habitat: Any, Planar (Agathos);', 'Habitat: Planar (Agathos);')
    def sprig(d): d['system']['abilities']['con'] = {**d['system']['abilities']['con'], 'value': 14, 'proficient': 0}
    edit('bestiary/creatures/sprigling.yml', sprig)
    def striker(d):
        st = d['flags']['neon-odyssey']['stations']
        for s in st:
            if s['name'] == 'Sensors': s['name'] = 'Signal Intercept'; s['kind'] = 'intercept'
        it = find_item(d, 'Sensors (Requires 1 Crew)'); it['name'] = 'Signal Intercept (Requires 1 Crew)'; it['system']['identifier'] = 'signal-intercept'
        it['system']['description']['value'] = '<p>Operate the striker’s communication or sensors system, or use the Focused Sweep action:</p>'
        fs = next(i for i in d['items'] if i['name'].startswith('Focused Sweep'))
        fs['system']['description']['value'] = '<p>Set the striker’s sensors to Sweep mode, and it gains Blindsight with a range of 5 hexes in the chosen fire arc until the start of its next turn.</p>'
    edit('bestiary/vehicles/striker.yml', striker)
    def bomber(d):
        for i in d['items']:
            v = i['system']['description']['value']
            if 'Pilot the bomber or use one of' in v: i['system']['description']['value'] = v.replace('Pilot the bomber or use one of', 'Pilot the bomber and use one of')
    edit('bestiary/vehicles/bomber.yml', bomber)
    def demo(d):
        for i in d['items']:
            i['system']['description']['value'] = i['system']['description']['value'].replace('reach 1 hexes', 'reach 1 hex')
    edit('bestiary/vehicles/demolisher.yml', demo)

def construct_companion():
    aid = mkid('pt21:construct-companion'); folder = load(P('bestiary/summons/wild-spirit.yml'))['folder']
    w = load(P('bestiary/summons/wild-spirit.yml'))
    st = w['items'][0]['_stats']
    def feat(name, text, act='', acts=None):
        iid = mkid(f'pt21:cc:{name}')
        return {'_id': iid, 'name': name, 'type': 'feat', 'img': 'icons/svg/upgrade.svg', 'effects': [], 'sort': 0,
                'system': {'description': {'value': f'<p>{text}</p>', 'chat': ''}, 'type': {'value': 'monster', 'subtype': ''}, 'uses': {'max': '', 'spent': 0, 'recovery': []},
                           'activation': {'type': act, 'value': None, 'condition': ''}, 'activities': acts or {}, 'properties': [], 'requirements': '',
                           'identifier': re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')},
                '_key': f'!actors.items!{aid}.{iid}', '_stats': st}
    jolt_t = 'Melee or Ranged Attack Roll: Bonus equals your spell attack modifier, reach 5 ft. or range 30 ft. Hit: 1d8 + 2 plus the spell’s level Lightning damage.'
    jolt = feat('Arc Jolt', jolt_t, 'action'); jid = mkid('pt21:cc:jolt:a'); jolt['system']['activities'] = {jid: attack_act(jid, jolt_t, 'action')}
    items = [feat('Creator Bond', 'Add the spell’s level to any ability check or saving throw the companion makes.'),
             feat('Evasion', 'If the companion is subjected to an effect that allows it to make a Dexterity saving throw to take only half damage, the companion takes no damage if it succeeds on the save and only half damage if it fails. It can’t use this trait if it has the Incapacitated condition.'),
             jolt,
             feat('Channel Magic', 'Trigger: You cast a spell that has a range of touch while the companion is within 120 feet of you. Response: The companion delivers the spell through its touch.', 'reaction')]
    ab = lambda v: {'value': v, 'proficient': 0}
    d = copy.deepcopy(w)
    d.update({'_id': aid, 'name': 'Construct Companion', 'folder': folder, 'items': items, 'effects': [], '_key': f'!actors!{aid}'})
    s = d['system']
    s['abilities'] = {'str': ab(4), 'dex': ab(15), 'con': ab(12), 'int': ab(10), 'wis': ab(10), 'cha': ab(7)}
    s['attributes']['ac'] = {'flat': 13, 'calc': 'natural'}
    s['attributes']['hp'] = {'value': 5, 'max': 5, 'formula': '', 'temp': None, 'tempmax': None}
    s['attributes']['movement'] = {'walk': '20', 'fly': '30', 'units': 'ft', 'hover': False}
    s['attributes']['senses'] = {'units': 'ft', 'special': '', 'ranges': {'darkvision': 60, 'blindsight': None, 'tremorsense': None, 'truesight': None}}
    s['details']['type'] = {'value': 'construct', 'subtype': '', 'custom': ''}
    s['details']['alignment'] = 'Neutral'
    s['details']['biography']['value'] = '<p>Summoned by the Construct Companion spell. HP 5 + 5 per spell level; it has a number of Hit Dice (d4s) equal to the spell’s level.</p>'
    s['traits'].update({'size': 'tiny', 'dr': {'value': []}, 'di': {'value': ['poison']}, 'ci': {'value': ['exhaustion', 'poisoned']},
                        'languages': {'value': [], 'custom': 'Telepathy 1 mile (works only with you)'}})
    s['skills'] = {}
    d['prototypeToken'].update({'name': 'Construct Companion', 'width': 0.5, 'height': 0.5})
    save(d, P('bestiary/summons/construct-companion.yml'))
    def spell(sp):
        acts = sp['system']['activities']; k = next(iter(acts))
        tmpl = load(glob.glob(P('spells', '*', 'summon-wildlife.yml'))[0])
        a = copy.deepcopy(next(iter(tmpl['system']['activities'].values())))
        a['_id'] = k
        a['profiles'] = [{'_id': mkid('pt21:cc:profile'), 'count': '1', 'cr': '', 'level': {'min': None, 'max': None}, 'name': '', 'uuid': f'Compendium.neon-odyssey.bestiary.Actor.{aid}'}]
        a['bonuses'] = {'ac': '', 'hd': '@item.level', 'hp': '5 * @item.level', 'attackDamage': '@item.level', 'saveDamage': '', 'healing': ''}
        sp['system']['activities'] = {k: a}
        v = sp['system']['description']['value']
        if 'Construct Companion stat block' not in v.replace('<strong>', '').replace('</strong>', '') and 'Creator Bond' not in v:
            pass
    edit('spells/level-2/construct-companion.yml', spell)
    log('added Construct Companion summon', aid)

def summon_spell_bonuses():
    actors = {}
    for f in glob.glob(P('bestiary/summons/*.yml')):
        d = load(f)
        if d.get('items') is None: continue
        txt = ' '.join(plain(i['system']['description']['value']) for i in d['items'])
        actors[d['_id']] = txt
    for f in glob.glob(P('spells', '*', '*.yml')):
        d = load(f); ch = False
        if 'system' not in d: continue
        for a in (d['system'].get('activities') or {}).values():
            if a['type'] != 'summon': continue
            txt = ' '.join(actors.get(p.get('uuid', '')[-16:], '') for p in a.get('profiles', []))
            if re.search(r'Hit: [^.]*the spell’s level', txt) and not a['bonuses'].get('attackDamage'): a['bonuses']['attackDamage'] = '@item.level'; ch = True
            if re.search(r'Failure: [^.]*the spell’s level', txt) and not a['bonuses'].get('saveDamage'): a['bonuses']['saveDamage'] = '@item.level'; ch = True
        if ch: save(d, f); log('summon bonus', os.path.basename(f))

if __name__ == '__main__':
    footer_cleanup()
    bestiary_cleanup()
    class_equipment()
    rules()
    species_and_features()
    bestiary_content()
    construct_companion()
    summon_spell_bonuses()
    print('\n'.join(LOG))
