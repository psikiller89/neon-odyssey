"""Playtest 2: merge v2 text into hand-edited features and strip class-table noise from descriptions."""
import json, os, re, glob, yaml
SRC = os.path.expanduser('~/work/neon-odyssey/packs/_source/features/')
B = json.load(open(os.path.expanduser('~/work/build/v2/outline.json')))
W = r"(?:\+?\d+(?:d\d+)?|[A-Z][\w’'\-]*|&#x27;\w*|feature|of|the|with|in|and|a|is|to|from)"
JUNK = re.compile(r"\s\+2 [A-Z]" + r"(?:[\s,]+" + W + r"|[A-Za-z’'\-]+)*?(?:[\s,]+\+?\d+(?:d\d+)?)(?=\s+[a-z]|</p>)")
NUMS = re.compile(r'(?:\s\d+){8,}(?=</p>)')
def clean(h):
    h2 = h
    for _ in range(3):
        m = re.search(r"\s\+2 [A-Z][^<]*", h2)
        if not m: break
        seg = m.group(0)
        # cut until the last numeric token followed by a lowercase prose word or end of paragraph
        mm = list(re.finditer(r"(\+?\d+(?:d\d+)?)(?=\s+(?:[a-z][a-z]+\b(?! feature)|$))", seg)) or list(re.finditer(r"\+?\d+(?:d\d+)?\s*$", seg))
        mm = [x for x in mm if len(re.findall(r'\b\d+\b', seg[:x.end()])) >= 4][:1]
        if not mm: break
        h2 = h2[:m.start()] + (seg[mm[-1].end():] if seg[mm[-1].end():].strip() else '') + h2[m.end():]
    return NUMS.sub('', h2)
def find(cls, sub, name):
    if sub is None: return next(f for f in B['classes'][cls]['features'] if f['name'] == name)
    for s in B['classes'][cls]['subclasses'] + [x for x in B['overdrive'] if x['class'] == cls]:
        if s['name'] == sub: return next(f for f in s['features'] if f['name'] == name)
NOTE = {'Full-System Upgrade': '<p><em>The module adds any Tactical Cybernetics implants you don’t already have when you gain this feature.</em></p>',
  'Aspect of Balance': '<p><em>Foundry: click Balance: Somber or Balance: Vital after a Short or Long Rest. Only that aspect’s Arbiter Spells stay prepared; Imbue buttons also shift your balance.</em></p>'}
M = [('Enforcer', 'Cyberguard', 'Full-System Upgrade', 'enforcer/cyberguard/full-system-upgrade-15.yml'), ('Esper', None, 'Unbound Psyche', 'esper/class-features/unbound-psyche-1.yml'),
  ('Esper', None, 'Psionic Wellspring', 'esper/class-features/psionic-wellspring-2.yml'), ('Gridrunner', None, 'Spellcasting', 'gridrunner/class-features/spellcasting-1.yml'),
  ('Juggernaut', None, 'Augmented Intuition', 'juggernaut/class-features/augmented-intuition-3.yml'), ('Oracle', None, 'Cosmic Conduit', 'oracle/class-features/cosmic-conduit-2.yml'),
  ('Primalist', None, 'Speech of the Untamed', 'primalist/class-features/speech-of-the-untamed-1.yml'), ('Scoundrel', None, 'Dirty Trick', 'scoundrel/class-features/dirty-trick-5.yml'),
  ('Enforcer', 'Arbiter', 'Aspect of Balance', 'enforcer/arbiter/aspect-of-balance-3.yml')]
def dump(p, d):
    with open(p, 'w') as fh: yaml.safe_dump(d, fh, sort_keys=False, allow_unicode=True, width=200)
for cls, sub, name, rel in M:
    p = SRC + rel; d = yaml.safe_load(open(p)); cur = d['system']['description']['value']
    h = find(cls, sub, name)['html']
    if name == 'Psionic Wellspring':
        tbl = re.search(r'<table>.*?</table>', cur, re.S).group(0)
        h = NUMS.sub('', h)
        h = h.replace('<p><strong>Converting Psi Points to Spell Slots.', tbl.join(['', '']) + '<p><strong>Converting Psi Points to Spell Slots.') if False else h + tbl
    if name == 'Aspect of Balance': cur = cur.split('</em></p>', 1)[1] if cur.startswith('<p><em>Foundry') else cur
    d['system']['description']['value'] = (NOTE.get(name, '') if name != 'Aspect of Balance' else NOTE[name]) + clean(h) if name != 'Full-System Upgrade' else clean(h) + NOTE[name]
    dump(p, d)
bad = []
RESTORE = {'cryptist/class-features/occult-magic-1.yml': ('Cryptist', 'Occult Magic'), 'disciple/class-features/unhindered-flow-2.yml': ('Disciple', 'Unhindered Flow'),
  'enforcer/class-features/cosmic-conduit-3.yml': ('Enforcer', 'Cosmic Conduit'), 'soldier/class-features/field-reposition-5.yml': ('Soldier', 'Field Reposition'),
  'esper/class-features/psychic-talent-1.yml': ('Esper', 'Psychic Talent'), 'machinist/class-features/manufacture-1.yml': ('Machinist', 'Manufacture')}
for rel, (cls, name) in RESTORE.items():
    p = SRC + rel; d = yaml.safe_load(open(p)); d['system']['description']['value'] = find(cls, None, name)['html']; dump(p, d)
for p in glob.glob(SRC + '**/*.yml', recursive=True):
    d = yaml.safe_load(open(p))
    if not isinstance(d, dict) or 'system' not in d: continue
    h = d['system']['description']['value']; h2 = clean(h)
    if h2 != h: d['system']['description']['value'] = h2; dump(p, d); bad.append(os.path.relpath(p, SRC))
    if re.search(r'(?:\s\+?\d+(?:d\d+)?){6,}', h2): print('STILL', os.path.relpath(p, SRC), re.search(r'.{40}(?:\s\+?\d+(?:d\d+)?){6,}.{20}', h2).group(0))
print('cleaned', bad)
