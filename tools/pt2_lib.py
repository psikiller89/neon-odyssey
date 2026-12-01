"""Helpers for hand-written Playtest 2 automation edits (idempotent: ids derive from seeds)."""
import os, yaml, copy
from autoact import base_activity, mkid
FEAT = os.path.expanduser('~/work/neon-odyssey/packs/_source/features/')
STATS = {"coreVersion": "14.360", "systemId": "dnd5e", "systemVersion": "6.0.6", "createdTime": None, "modifiedTime": None, "lastModifiedBy": None,
  "duplicateSource": None, "exportSource": None, "compendiumSource": None}
class F:
    def __init__(s, rel): s.p = FEAT + rel; s.d = yaml.safe_load(open(s.p)); s.sy = s.d['system']; s.id = s.d['_id']
    def __enter__(s): return s
    def __exit__(s, *e):
        if e[0] is None:
            with open(s.p, 'w') as fh: yaml.safe_dump(s.d, fh, sort_keys=False, allow_unicode=True, width=200)
    @property
    def acts(s): return s.sy['activities']
    def a(s, name):
        return next(x for x in s.acts.values() if (x.get('name') or '') == name or (x.get('name') or '').startswith(name))
    def ren(s, old, new):
        x = next((v for v in s.acts.values() if (v.get('name') or '').startswith(old)), None) or next((v for v in s.acts.values() if v.get('name') == new), None)
        x['name'] = new; return x
    def drop(s, *names):
        s.sy['activities'] = {k: v for k, v in s.acts.items() if not any((v.get('name') or '').startswith(n) for n in names)}
    def uses(s, mx, per='lr', extra=()):
        s.sy['uses'] = {'max': str(mx) if mx != '' else '', 'spent': s.sy.get('uses', {}).get('spent', 0),
          'recovery': ([{'period': per, 'type': 'recoverAll'}] if per else []) + list(extra)}
    def add(s, typ, name, act='special', *, cond='', uses=False, rng=None, dmg=None, save=None, onsave='none', heal=None, tmpl=None, effects=(), dc='spellcasting', units='ft'):
        x = base_activity(typ, f'pt2:{s.id}:{name}', act, name)
        old = next((v for v in s.acts.values() if v.get('name') == name), None)
        if old: x['_id'] = old['_id']; del s.acts[old['_id']]
        x['activation']['condition'] = cond
        x['consumption']['spellSlot'] = False
        if uses: x['consumption']['targets'] = [{'type': 'itemUses', 'value': '1', 'target': '', 'scaling': {'mode': '', 'formula': ''}}]
        if rng: x['range'] = {'override': False, 'units': units, 'value': str(rng), 'special': ''}
        if tmpl: x['target']['template'].update({'type': tmpl[0], 'size': str(tmpl[1])}); x['target']['prompt'] = True
        if typ in ('damage', 'save', 'attack'): x['damage'] = {'critical': {'allow': False, 'bonus': ''}, 'parts': dmg or []}
        if typ == 'save': x['save'] = {'ability': [save] if isinstance(save, str) else list(save), 'dc': {'calculation': dc, 'formula': ''}}; x['damage']['onSave'] = onsave
        if typ == 'heal': x['healing'] = heal
        x['effects'] = [{'_id': e, 'riders': {'activity': [], 'effect': [], 'item': []}} for e in effects]
        s.acts[x['_id']] = x; return x
    def effect(s, name, changes=(), statuses=(), desc='', transfer=False, dur=None):
        eid = mkid(f'pt2e:{s.id}:{name}')
        s.d['effects'] = [e for e in s.d.get('effects', []) if e['_id'] != eid and e['name'] != name]
        s.d['effects'].append({'_id': eid, 'name': name, 'img': s.d.get('img') or 'icons/svg/upgrade.svg', 'type': 'base',
          'system': {'changes': [{'key': k, 'value': str(v), 'priority': None, 'type': t, 'phase': 'initial', '_id': mkid(f'pt2c:{eid}:{k}')} for k, t, v in changes]},
          'disabled': False, 'transfer': transfer, 'duration': dur or {'value': None, 'units': 'seconds', 'expiry': None, 'expired': False},
          'description': desc, 'tint': '#ffffff', 'statuses': list(statuses), 'sort': 0, 'flags': {}, 'origin': None, 'start': None, 'showIcon': 1, 'folder': None,
          '_stats': dict(STATS), '_key': f'!items.effects!{s.id}.{eid}'})
        return eid
def P(n=None, d=None, types=(), formula=None, bonus=''):
    p = {'number': n, 'denomination': d, 'bonus': bonus, 'types': list(types), 'custom': {'enabled': bool(formula), 'formula': formula or ''}, 'scaling': {'mode': '', 'number': None, 'formula': ''}}
    return p
def lvl(cls, steps, die):
    """dice count growing at class levels: lvl('cryptist',[10],6) -> (1 + min(1, floor(@classes.cryptist.levels / 10)))d6"""
    return '(1 + ' + ' + '.join(f'min(1, floor(@classes.{cls}.levels / {s}))' for s in steps) + f')d{die}'
