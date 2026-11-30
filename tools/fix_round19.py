#!/usr/bin/env python3
"""Round 19: Disciple weapon enchantments for Anomaly (Hyper Arsenal) and Ghostframe (Blade Master)."""
import os,copy
exec(''.join(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'fix_round7.py')).readlines()[:81]))
CT=L('features/disciple/class-features/combat-tradition-1.yml')
CT_ACT=next(a for a in CT['system']['activities'].values() if a['name']=='Master Simple Weapon')
CT_EFF=next(e for e in CT['effects'] if e['type']=='enchantment')
def disciple(path,specs,note):
    d=L(path); iid=d['_id']
    keep={e['_id'] for e in d['effects'] if not e.get('flags',{}).get('neon-odyssey',{}).get('r19')}
    d['effects']=[e for e in d['effects'] if e['_id'] in keep]
    d['system']['activities']={k:v for k,v in d['system']['activities'].items() if not v.get('flags',{}).get('neon-odyssey',{}).get('r19')}
    for tag,name,cats,props,extra in specs:
        e=copy.deepcopy(CT_EFF); eid=mkid(iid+':r19eff:'+tag)
        e.update({'_id':eid,'name':name,'_key':f'!items.effects!{iid}.{eid}','flags':{'neon-odyssey':{'r19':True}}})
        e['system']['changes']=[dict(c,_id=mkid(eid+c['key'])) for c in e['system']['changes']]+[dict(chg('system.properties',p,'add'),_id=mkid(eid+p)) for p in extra]
        e['description']=f'<p>{note}</p>'+e['description']; d['effects'].append(e)
        a=copy.deepcopy(CT_ACT); aid=mkid(iid+':r19act:'+tag)
        a.update({'_id':aid,'name':name,'flags':{'neon-odyssey':{'r19':True}}})
        a['effects']=[{'_id':eid,'level':{'min':None,'max':None},'riders':{'activity':[],'effect':[],'item':[]},'uuid':None}]
        a['restrictions']={'allowMagical':True,'categories':cats,'properties':props,'type':'weapon'}
        d['system']['activities'][aid]=a
    D(path,d); print('ok',d['name'],len(specs))
disciple('features/disciple/anomaly/glitch-in-the-hypergrid-3.yml',
  [('sr','Hyper Arsenal: Simple Ranged Weapon',['simpleR'],[],[]),
   ('smg','Hyper Arsenal: Submachine Gun (Light)',['simpleR'],[],['lgt'])],
  'Hyper Arsenal: this Simple Ranged weapon is a Disciple weapon for you (Submachine Guns also gain the Light property).')
disciple('features/disciple/ghostframe/infiltration-and-elimination-3.yml',
  [('cs','Blade Master: Combat Sword',['martialM'],[],[])],
  'Blade Master: Combat Swords are Disciple weapons for you.')
# Impossible No More: the form affects you; apply its effect to yourself on use (players can't apply effects to untargeted creatures).
p='features/disciple/anomaly/impossible-no-more-17.yml'; d=L(p)
a=next(a for a in d['system']['activities'].values() if a['name']=='Impossible No More')
a['target']['affects']={'choice':False,'count':'','type':'self'}
a['flags']={'neon-odyssey':{'autoSelf':True}}
D(p,d); print('ok',d['name'])
