"""Apply Playtest 2 changelog fixes to existing monsters by re-parsing their v2 stat blocks (run from ~/work/build)."""
import sys, re, glob, os, yaml; sys.path.insert(0, '.')
import gen_bestiary as gb, pymupdf
from common import ident
B = os.path.expanduser('~/work/neon-odyssey/packs/_source/bestiary/')
A = '/home/ubuntu/attachments/'
ITEMS = {'Abyssal Snapper': ['Cling', 'Voracious Bite'], 'Brood Swarmer': ['Scatter'], 'Codeshaper': ['Deletion Screen'], 'Drift Gaunt Lieutenant': ['Unmask'],
  'Battle Bot': ['Tactical Network'], 'Chatterling': ['Discordant Tone'], 'Harmonic Kindred': ['Vital Rejuvenation'], 'Omnibot': ['Taser'], 'Spy Drone': ['Cloaking']}
SCALAR = {'Boombot', 'Calamity Spawn', 'Drift Gaunt Cadet', 'Jawtrap', 'Marine Sergeant', 'Security Bot', 'Vort Larva', 'Vort Drone'} | set(ITEMS)
SRC = [(glob.glob(A + '*/Outrunners*Playtest_2.pdf')[0], range(243, 255), 'creatures', 'creature:'), (glob.glob(A + '*/Cosmic_Codex*Playtest_2.pdf')[0], range(6, 72), 'cosmic-codex', 'codex:')]
done = []
for f, pr, fd, seed in SRC:
    gb.DOC = pymupdf.open(f)
    for pn in pr:
        full = '\n' + gb.DOC[pn - 1].get_text()
        ms = list(re.finditer(r'\n([A-Z][\w’\'\- ]+)\n(?:Tiny|Small|Medium|Large|Huge|Gargantuan)[^\n]*\n', full))
        for r, m in enumerate(ms):
            name = m.group(1)
            if name not in SCALAR: continue
            p = f'{B}{fd}/{ident(name)}.yml'; E = yaml.safe_load(open(p))
            d = gb.parse_block(full[m.start():ms[r + 1].start() if r + 1 < len(ms) else len(full)])
            N = gb.actor(d, name, '', E['img'], E['prototypeToken']['texture']['src'], seed + name, E['folder'])
            es, ns = E['system'], N['system']
            es['abilities'] = ns['abilities']
            for k in ('ac', 'hp'): es['attributes'][k] = ns['attributes'][k]
            for k, v in ns['attributes']['movement'].items(): es['attributes']['movement'][k] = v
            for k in ('dr', 'di', 'ci'): es['traits'][k] = ns['traits'][k]
            es['traits']['languages']['custom'] = ns['traits']['languages']['custom']
            for nm in ITEMS.get(name, []):
                new = next((i for i in N['items'] if i['name'].startswith(nm)), None)
                if not new: print('NOT FOUND', name, nm); continue
                i = next((k for k, x in enumerate(E['items']) if x['name'].startswith(nm)), None)
                if i is None: new['_key'] = f"!actors.items!{E['_id']}.{new['_id']}"; E['items'].append(new)
                else: new['_id'] = E['items'][i]['_id']; new['_key'] = E['items'][i]['_key']; E['items'][i] = new
            yaml.safe_dump(E, open(p, 'w'), sort_keys=False, allow_unicode=True, width=200); done.append(name)
print(sorted(done), sorted(SCALAR - set(done)))
