#!/usr/bin/env python3
"""Round 21: Exomech exosuit as an armor enchantment; Enter / Exit toggles piloting and dons the exosuit."""
import os,copy
exec(''.join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fix_round7.py')).readlines()[:81]))
CT=L('features/disciple/class-features/combat-tradition-1.yml')
CT_ACT=next(a for a in CT['system']['activities'].values() if a['name']=='Master Simple Weapon')
CT_EFF=next(e for e in CT['effects'] if e['type']=='enchantment')
P='features/soldier/exomech/bonded-exosuit-3.yml'
d=L(P); iid=d['_id']
d['effects']=[e for e in d['effects'] if not e.get('flags',{}).get('neon-odyssey',{}).get('exosuit')]
acts=d['system']['activities']
for k in [k for k,v in acts.items() if v.get('flags',{}).get('neon-odyssey',{}).get('exosuit')]: del acts[k]
eid=mkid(iid+':r21eff'); e=copy.deepcopy(CT_EFF)
e.update({'_id':eid,'name':'Exosuit','_key':f'!items.effects!{iid}.{eid}','img':d['img'],
  'flags':{'dnd5e':{'riders':{}},'neon-odyssey':{'exosuit':True}},
  'description':'<p><strong>Exosuit (Steel Skin).</strong> Built-in Environment Seals and Dynasteel Plating modules (+2 AC; can\'t be removed), two additional open mod slots, and no Strength requirement for you. Entering the exosuit dons it; exiting takes it off.</p>'})
e['system']['changes']=[dict(c,_id=mkid(eid+c['key'])) for c in [
  chg('name','{} (Exosuit)','override'), chg('system.armor.value','2','add'), chg('system.strength','0','override')]]
d['effects'].append(e)
aid=mkid(iid+':r21act'); a=copy.deepcopy(CT_ACT)
a.update({'_id':aid,'name':'Create Exosuit','flags':{'neon-odyssey':{'exosuit':True}}})
a['activation']={'condition':"Finish a Long Rest with Mechanic's Tools and a suit of Heavy Armor",'override':False,'type':'special','value':None}
a['effects']=[{'_id':eid,'level':{'min':None,'max':None},'riders':{'activity':[],'effect':[],'item':[]},'uuid':None}]
a['restrictions']={'allowMagical':True,'categories':['heavy'],'properties':[],'type':'equipment'}
acts[aid]=a
ent=next(v for v in acts.values() if v['name']=='Enter / Exit Exosuit')
ent['flags']={'neon-odyssey':{'autoSelf':True,'toggle':True}}
D(P,d); print('ok',d['name'])
