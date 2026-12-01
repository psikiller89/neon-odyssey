"""Playtest 2 new monsters (Handbook creatures, Cosmic Codex, Overdrive bestiary). Run from ~/work/build."""
import sys, re, glob, os, json, copy; sys.path.insert(0, '.')
import gen_bestiary as gb, pymupdf
from common import ident, write, uuid, SRC_HB
EX = {os.path.basename(p)[:-4] for p in glob.glob(os.path.expanduser('~/work/neon-odyssey/packs/_source/bestiary/*/*.yml'))}
A = '/home/ubuntu/attachments/'
def src(book): s = copy.deepcopy(SRC_HB); s['book'] = book; s['custom'] = ''; return s
SRC = [(glob.glob(A + '*/Outrunners*Playtest_2.pdf')[0], range(243, 255), ('creatures', 'Bestiary', 0), 'creature:', "Neon Odyssey: Outrunner's Handbook"),
       (glob.glob(A + '*/Cosmic_Codex*Playtest_2.pdf')[0], range(6, 72), ('cosmic-codex', 'Cosmic Codex Monsters', 4), 'codex:', 'Neon Odyssey: Cosmic Codex'),
       (glob.glob(A + '*/Overdrive*Playtest_2.pdf')[0], range(66, 82), ('overdrive', 'Overdrive Monsters', 5), 'overdrive:', 'Neon Odyssey: Overdrive Expansion')]
out = {}
for f, pr, (fd, fname, sort), seed, book in SRC:
    gb.DOC = pymupdf.open(f); fo = gb.folder('bestiary', fd, fname, typ='Actor', sort=sort) if sort else gb.folder('bestiary', fd, fname, typ='Actor')
    for pn in pr:
        full = '\n' + gb.DOC[pn - 1].get_text()
        ms = list(re.finditer(r'\n([A-Z][\w’\'\- ]+)\n(?:Tiny|Small|Medium|Large|Huge|Gargantuan)[^\n]*\n', full))
        for r, m in enumerate(ms):
            name = m.group(1)
            if ident(name) in EX: continue
            d = gb.parse_block(full[m.start():ms[r + 1].start() if r + 1 < len(ms) else len(full)])
            lore = full[:ms[0].start()].split('NEON ODYSSEY')[0]
            bio = '<p>' + '</p><p>'.join(x.strip().replace('\n', ' ') for x in re.split(r'\n(?=[A-Z])', lore) if x.strip()) + '</p>'
            img, tok = gb.art(pn, name, r)
            a = gb.actor(d, name, bio, img or 'icons/svg/mystery-man.svg', tok or img or 'icons/svg/mystery-man.svg', seed + name, fo)
            a['system']['details']['source'] = src(book)
            write('bestiary', f'{fd}/{ident(name)}.yml', a, kind='actors'); out[name] = uuid('bestiary', a['_id'], 'Actor'); print(name, bool(img), end=' | ')
json.dump(out, open(os.path.expanduser('~/work/build/v2/pt2_monsters.json'), 'w'), indent=1); print('\n', len(out))
