#!/usr/bin/env python3
"""Round 20: Disciple weapons keep their own damage; a rider attack uses the Combat Tradition die instead, so the player chooses."""
import os,copy
exec(''.join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fix_round7.py')).readlines()[:81]))
RID='w1iULzeSjTNs16nf'
SWORD=L('items/weapons/martial-melee/combat-sword.yml')
ATK=copy.deepcopy(SWORD['system']['activities']['1PlqouocwyQWGNG0'])
ATK.update({'_id':RID,'name':'Attack (Combat Tradition Die)','sort':100000,'flags':{'neon-odyssey':{'discipleDie':True}}})
ATK['attack']['type']['value']=''
ATK['damage']={'critical':{'bonus':''},'includeBase':False,'parts':[{'bonus':'','custom':{'enabled':True,'formula':'@scale.disciple.die + @mod'},
  'denomination':None,'number':None,'scaling':{'formula':'','mode':'','number':None},'types':[]}]}
for path in ['features/disciple/class-features/combat-tradition-1.yml','features/disciple/anomaly/glitch-in-the-hypergrid-3.yml',
             'features/disciple/ghostframe/infiltration-and-elimination-3.yml']:
    d=L(path)
    for e in d['effects']:
        if e['type']=='enchantment':
            e['system']['changes']=[c for c in e['system']['changes'] if not c['key'].startswith('system.damage.base.custom')]
    acts=d['system']['activities']
    for a in acts.values():
        if a['type']=='enchant':
            for ref in a['effects']: ref['riders']['activity']=[RID]
    acts[RID]=copy.deepcopy(ATK)
    D(path,d); print('ok',d['name'])
