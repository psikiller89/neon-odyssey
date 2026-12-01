"""Playtest 2 rules journal pages (run from ~/work/build, PYTHONPATH=tools)."""
import os, json, glob, yaml, importlib.util
from autoact import mkid
import gen_rules as GR
sp = importlib.util.spec_from_file_location('ex2', os.path.expanduser('~/work/build/v2/extract.py')); EX = importlib.util.module_from_spec(sp); sp.loader.exec_module(EX)
HB = glob.glob('/home/ubuntu/attachments/*/Outrunners*Playtest_2.pdf')[0]
X = EX.extract(HB, range(15, 19)); X2 = EX.extract(HB, [202])  # extract() page indexes are 0-based
LM = json.load(open(os.path.expanduser('~/work/build/v2/lines.json')))['handbook']
N = lambda l: ' '.join(l.get('text', '').split()).upper()
def cut(ls, start, stop=None):
    i = next(k for k, l in enumerate(ls) if N(l).startswith(start))
    j = next((k for k, l in enumerate(ls) if k > i and N(l).startswith(stop)), len(ls)) if stop else len(ls)
    return ls[i:j]
pages = [('Computers & Technology Skills, Backgrounds, Languages', cut(X, 'CREATING YOUR CHARACTER', 'NEW RULE: AETHER EXPOSURE')),
         ('Aether Exposure & Grid Spiking', cut(X, 'NEW RULE: AETHER EXPOSURE', 'NEW SYSTEM: ZERO GRAVITY')),
         ('Zero Gravity', cut(X, 'NEW SYSTEM: ZERO GRAVITY')),
         ('Equipment Rules (Currency, Weapon Properties, Modules)', [l for l in LM if 186 <= l['p'] <= 190]),
         ('Lifestyle, Hirelings & Spellcasting Services', [l for l in LM if 201 <= l['p'] <= 202]),
         ('Hypertech Spellcasting', cut(X2, 'HYPERTECH SPELLCASTING', 'SPELL DESCRIPTIONS')),
         ('Vehicle Rules', EX.extract(HB, range(222, 227))),
         ('Starship Rules', EX.extract(HB, range(230, 237)))]
P = os.path.expanduser('~/work/neon-odyssey/packs/_source/rules/neon-odyssey-rules.yml'); J = yaml.safe_load(open(P))
by = {p['name']: p for p in J['pages']}
for name, ls in pages:
    html = GR.render(ls)
    if name in by: by[name]['text']['content'] = html
    else:
        pg = dict(J['pages'][0]); pg = json.loads(json.dumps(pg)); pg['_id'] = mkid('rules:' + name); pg['name'] = name; pg['text']['content'] = html
        pg['_key'] = f'!journal.pages!{J["_id"]}.{pg["_id"]}'; J['pages'].append(pg)
order = [n for n, _ in pages[:3]] + ['Equipment Rules (Currency, Weapon Properties, Modules)', 'Lifestyle, Hirelings & Spellcasting Services', 'Hypertech Spellcasting', 'Vehicle Rules', 'Starship Rules']
J['pages'].sort(key=lambda p: order.index(p['name']) if p['name'] in order else 99)
for i, p in enumerate(J['pages']): p['sort'] = (i + 1) * 100000
yaml.safe_dump(J, open(P, 'w'), sort_keys=False, allow_unicode=True, width=200)
print([(p['name'][:30], len(p['text']['content'])) for p in J['pages']])
