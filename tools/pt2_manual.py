"""Playtest 2 hand automation (run after pt2_classes/pt2_fixdesc/pt2_reauto). Idempotent."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pt2_lib import F, P, lvl
import copy
TONES = ['cold', 'acid', 'lightning', 'psychic']
# ---------- Cryptist
with F('cryptist/cacophonous/invoke-cacophony-3.yml') as f:
    for n, t in (('Entropy', 'cold'), ('Instinct', 'acid'), ('Progress', 'lightning'), ('Thrill', 'psychic')):
        x = f.a(n); x['activation'].update(type='special', condition='Once on your turn, when you damage an enemy')
        x['damage']['parts'] = [P(formula=lvl('cryptist', [10], 6), types=[t])]
    f.a('Entropy')['description']['chatFlavor'] = 'Gain Temporary Hit Points equal to the damage rolled + your spellcasting modifier.'
with F('cryptist/cacophonous/mark-of-discord-6.yml') as f:
    x = f.a('Mark of Discord'); x['damage'] = {'onSave': 'half', 'parts': [P(2, 8, TONES)]}
    f.drop('Mark of Discord: Start of Turn')
    f.add('save', 'Mark of Discord: End of Turn', cond='End of each of the cursed target’s turns (success: half damage, curse ends)', save='wis', onsave='half', dmg=[P(2, 8, TONES)])
with F('cryptist/deepsworn/sign-of-annihilation-3.yml') as f:
    f.drop('Hex (free)', 'Consuming Annihilation')
    f.add('utility', 'Sign of Annihilation', 'bonus', uses=True, rng=60)
    f.add('damage', 'Sign of Annihilation: Extra Damage', cond='When you hit the cursed target with an attack roll', dmg=[P(1, 6, ['force', 'psychic'])])
    f.a('Sign of Annihilation (start of turn)')['activation']['condition'] = 'Start of each turn of the cursed creature'
    f.uses(1, 'lr')
with F('cryptist/primeval/herald-of-calamity-14.yml') as f:
    f.add('damage', 'Herald: Cold (extra)', dmg=[P(1, 10, ['cold'])], cond='Creature fails its save in a Cold fissure')
    f.add('damage', 'Herald: Burning', dmg=[P(1, 10, ['fire'])], cond='Start of each turn of a burning creature')
with F('cryptist/deepsworn/abyssal-study-3.yml') as f:
    f.effect('Abyssal Study', [('system.traits.languages.communication.telepathy.value', 'upgrade', 30), ('system.traits.languages.custom', 'add', 'Hadalic;Ryliath')], transfer=True)
with F('cryptist/shadowtongue/confounding-utterance-3.yml') as f:
    x = next(iter(f.acts.values())); x['name'] = 'Confounding Utterance'; x['range'] = {'override': False, 'units': 'ft', 'value': '30', 'special': ''}
    x['description']['chatFlavor'] = 'Impose Disadvantage on the attack roll or ability check. No use spent if the target is Charmed.'
# ---------- Cryptist (cont.)
with F('cryptist/cacophonous/spreading-corruption-10.yml') as f:
    x = f.a('Hex'); x['spell']['properties'] = ['vocal', 'somatic', 'concentration']; x['rng'] = None
    x['description']['chatFlavor'] = 'No Concentration; duration 1 minute.'
# ---------- Enforcer
with F('enforcer/class-features/cosmic-wrath-11.yml') as f:
    f.d['effects'] = [e for e in f.d['effects'] if e['name'] != 'Radiant Strikes']
    f.add('damage', 'Cosmic Wrath', cond='When you hit with a weapon or an Unarmed Strike', dmg=[P(1, 8, ['lightning', 'necrotic', 'radiant'])])
with F('enforcer/renegade/rage-of-the-streets-3.yml') as f:
    x = f.a('Rage of the Streets'); x['activation'].update(type='special', condition='When you take the Attack action')
    x = f.a('Rage Strike'); x['activation'].update(type='special', condition='Extra attack when you take the Attack action')
    x['damage']['parts'][0]['custom']['formula'] = '@scale.renegade.street-brawler + min(0, @abilities.str.mod)'
with F('enforcer/supersprite/spinning-shell-7.yml') as f:
    f.a('Spinning Shell')['activation'].update(type='special', condition='When you or an ally in your Zone of Safety (not Incapacitated) is hit by an attack roll')
with F('enforcer/arbiter/warden-of-life-and-death-15.yml') as f:
    f.a('Vital Deflection')['roll'] = {'formula': '2d8 + max(1, @abilities.cha.mod)', 'name': 'Damage Reduced', 'prompt': False, 'visible': True}
    f.add('save', 'Vital Deflection: Radiant', cond='If the damage is reduced to 0', save='dex', rng=30, dmg=[P(formula='max(1, @abilities.cha.mod)', types=['radiant'])])
with F('enforcer/cyberguard/implant-optical-scanner.yml') as f:
    f.d['effects'][0]['system']['changes'][0]['type'] = 'add'
    f.sy['description']['value'] = '<p>You gain Darkvision with a range of 60 feet (if you already have Darkvision, its range increases by 60 feet), and you have Advantage on Intelligence (Investigation) and Wisdom (Perception) checks.</p>'
with F('enforcer/cyberguard/implant-vox-amplifier.yml') as f:
    f.sy['description']['value'] = ('<p><strong>Booming Voice.</strong> Your voice can be audible to 300 feet.</p><p><strong>Commanding Authority.</strong> You can cast <em>Command</em> once without a spell slot (regained on a Long Rest); the target has Disadvantage on its save.</p>'
      '<p><strong>Panic Inducer.</strong> When a creature succeeds on a saving throw you forced it to make, you can take a Reaction to give it the Frightened condition until the start of your next turn. Charisma modifier (min 1) uses per Long Rest.</p>')
    eid = f.effect('Panic Inducer: Frightened', statuses=['frightened'], dur={'value': 1, 'units': 'rounds', 'expiry': 'turnStart', 'expired': False})
    x = f.add('utility', 'Panic Inducer', 'reaction', cond='A creature succeeds on a saving throw you forced it to make', effects=[eid])
    x['uses'] = {'spent': 0, 'max': 'max(1, @abilities.cha.mod)', 'recovery': [{'period': 'lr', 'type': 'recoverAll'}]}
    x['consumption']['targets'] = [{'type': 'activityUses', 'value': '1', 'target': '', 'scaling': {}}]
import yaml
from autoact import mkid
_tc = FEAT_TC = os.path.expanduser('~/work/neon-odyssey/packs/_source/features/enforcer/cyberguard/implant-tactical-computer.yml')
d = yaml.safe_load(open(os.path.expanduser('~/work/neon-odyssey/packs/_source/features/enforcer/cyberguard/implant-optical-scanner.yml')))
d['_id'] = mkid('pt2:implant-tactical-computer'); d['_key'] = f"!items!{d['_id']}"; d['name'] = 'Tactical Computer'
d['system']['identifier'] = 'implant-tactical-computer'
d['system']['description']['value'] = '<p>You have Advantage on Initiative rolls, and Ranged weapons you are holding gain the Close Quarters property.</p>'
e = d['effects'][0]; e['_id'] = mkid('pt2e:tactical-computer'); e['name'] = 'Tactical Computer'; e['_key'] = f"!items.effects!{d['_id']}.{e['_id']}"
e['system']['changes'] = [{'key': 'system.attributes.init.roll.mode', 'value': '1', 'priority': None, 'type': 'add', 'phase': 'initial', '_id': mkid('pt2c:tc-init')}]
yaml.safe_dump(d, open(_tc, 'w'), sort_keys=False, allow_unicode=True, width=200)
with F('enforcer/cyberguard/tactical-cybernetics-3.yml') as f:
    pool = f.sy['advancement']['gkT6MstH7jWSKZPe']['configuration']['pool']
    u = f"Compendium.neon-odyssey.features.Item.{d['_id']}"
    if not any(p['uuid'] == u for p in pool): pool.append({'uuid': u, 'sort': 0})
# ---------- Esper
PSI = lambda n: {'type': 'itemUses', 'value': str(n), 'target': 'feat:psionic-wellspring', 'scaling': {}}
with F('esper/psychonaut/collapse-identity-6.yml') as f:
    x = f.add('utility', 'Restore Ego Death (3 Psi Points)', 'none'); x['consumption']['targets'] = [PSI(3), {'type': 'itemUses', 'value': '-1', 'target': '', 'scaling': {}}]
with F('esper/warhead/go-nuclear-18.yml') as f:
    f.drop('Restore Use')
    x = f.a('Go Nuclear'); x['damage']['parts'] = [P(7, 10, ['force'])]; x['damage']['onSave'] = 'half'; x['target']['template'].update(type='radius', size='60')
    f.add('save', 'Go Nuclear: Excluding Creatures (you)', cond='If you excluded creatures: on a failed save you take Force damage equal to half the total rolled', save='con')
with F('esper/warhead/unstable-detonation-6.yml') as f:
    f.add('damage', 'Unstable Detonation: Exclude Creatures', cond='Take 1d6 Force damage (ignores Resistance and Immunity) to exclude creatures', dmg=[P(1, 6, ['force'])])
with F('esper/warhead/powerful-telekinesis-3.yml') as f:
    x = next(iter(f.acts.values())); x['name'] = 'Strength of Mind: Mage Hand'
    x['description']['chatFlavor'] = 'Cast and control Mage Hand as a Bonus Action; it can carry 10 lb × your spellcasting ability score.'
with F('esper/warhead/volatile-mind-3.yml') as f:
    f.drop('Destructive Psi: Spread')
    f.add('damage', 'Blast Radius: Collision', cond='Unbound Psyche active: a creature pushed by Psionic Thrust hits a creature or object', dmg=[P(1, 6, ['force'])])
    x = f.add('utility', 'Destructive Psi: Change to Force (1 Psi Point)', 'none'); x['consumption']['targets'] = [PSI(1)]
with F('esper/symbiote/symbiotic-carnage-6.yml') as f:
    f.sy['uses']['max'] = 'max(1, @attributes.spell.mod)'
# ---------- Gridrunner
with F('gridrunner/virus/infection-vector-3.yml') as f:
    f.uses(1, 'sr'); SLOT_RESTORE = copy.deepcopy(f.a('Restore Use')['consumption'])
with F('gridrunner/virus/malware-3.yml') as f:
    x = f.add('utility', 'Malware: Subtract 1d6', cond='Once per curse, when the target succeeds on a D20 Test'); x['roll'] = {'formula': '1d6', 'name': 'Subtract', 'prompt': False, 'visible': True}
    f.add('utility', 'Malware: Spread', 'reaction', cond='Start of the cursed target’s turn: curse a creature within 10 feet of it', rng=10)
# ---------- Icon
with F('icon/headbanger/iron-anthem-14.yml') as f:
    f.a('Power Chord')['activation'].update(type='special', condition='When an affected creature is hit by an attack roll (once per turn)')
with F('icon/holostar/prismatic-hologram-3.yml') as f:
    f.drop('Harmonize')
    f.uses('max(1, @abilities.cha.mod)', 'lr', extra=[{'period': 'sr', 'type': 'formula', 'formula': '1'}])
    x = f.add('utility', 'Duet: Performance Die'); x['roll'] = {'formula': '1d4', 'name': 'Performance bonus', 'prompt': False, 'visible': True}
with F('icon/holostar/glitz-and-glamour-3.yml') as f:
    f.drop('Lightshow (Silent Image', 'Restore Use (Iconic')
    f.uses(1, 'sr')
    f.add('utility', 'Empower Hologram', 'bonus', uses=True, cond='While your Prismatic Hologram is active (1 minute)')
    x = f.add('utility', 'Restore Use (Spell Slot)', 'none'); x['consumption'] = copy.deepcopy(SLOT_RESTORE)
    x = f.add('utility', 'Harmonize', 'reaction', rng=30, cond='A creature within 30 ft of the hologram succeeds or fails a D20 Test'); x['roll'] = {'formula': '1d4', 'name': 'Add or subtract', 'prompt': False, 'visible': True}
with F('icon/holostar/dazzling-display-6.yml') as f:
    eid = f.effect('Lightshow: Blinded', statuses=['blinded'])
    f.add('save', 'Lightshow', 'action', save='con', rng=30, effects=[eid], cond='Once per Glitz and Glamour; on a success the target subtracts 1d4 from attack rolls until the start of your next turn')
with F('icon/holostar/holo-headliner-14.yml') as f:
    eid = f.effect('Lightshow: Blinded', statuses=['blinded'])
    f.add('save', 'Lightshow (30-ft Cone)', 'action', save='con', tmpl=('cone', 30), effects=[eid], cond='Once per Glitz and Glamour; originates from your hologram')
# ---------- Juggernaut
SURGE = '@scale.juggernaut.rage-damage'
with F('juggernaut/rampager/devastating-rampage-14.yml') as f:
    f.sy['activities'] = {k: v for k, v in f.acts.items() if v.get('name')}
    f.d['effects'] = [e for e in f.d['effects'] if e['name'] != 'Prone']
    f.add('utility', 'Devastating Rampage', uses=True, cond='When you activate your Surge, or at the start of your turn while it is active (1 minute)')
with F('juggernaut/scrapper/fury-of-the-road-14.yml') as f:
    f.ren('Create Cruising Bike', 'Create Vehicle (Cargo Hauler, Cruising Bike or Speeder)')
    f.ren('Detonate Bike', 'Detonate Vehicle')
with F('juggernaut/scrapper/junkyard-ingenuity-6.yml') as f:
    x = f.ren('Boombounce', 'Junk Jet'); x['description']['chatFlavor'] = 'Leap up to twice your Strength score in feet; up to your Strength modifier allies within 10 ft jump with you.'
with F('juggernaut/scrapper/scrap-modder-3.yml') as f:
    f.a('Scrapburst')['damage']['parts'] = [P(formula=f'({SURGE})d6', types=['thunder'])]
with F('juggernaut/scrapper/scrap-trap-10.yml') as f:
    f.drop('Rusty Spikes')
    f.add('utility', 'Set Spring Trap', 'special', rng=30, cond='Replace one attack of the Attack action')
    f.add('damage', 'Zaptrap', cond='A creature fails its save against your trap (can’t take Reactions until it escapes)', dmg=[P(1, 12, ['lightning'])])
    f.add('damage', 'Phospho-Flare: Burning', cond='Start of each turn of a burning creature', dmg=[P(1, 4, ['fire'])])
with F('juggernaut/mutant/mutagenic-flesh-3.yml') as f:
    x = f.a('Caustic Secretions'); x['activation'].update(type='special', condition='A creature within 5 ft (30 ft at level 10+... see text) damages you')
    x['damage']['parts'] = [P(formula=f'{SURGE} + @abilities.str.mod', types=['acid', 'necrotic'])]
    f.add('damage', 'Caustic Secretions: Clinging Burn', cond='Start of each of the target’s turns', dmg=[P(1, 4, ['acid', 'necrotic'])])
with F('juggernaut/mutant/feed-on-anguish-6.yml') as f:
    f.sy['activities'] = {}; f.d['effects'] = []
    f.uses('max(1, @abilities.str.mod)', 'lr')
    f.add('utility', 'Feed on Anguish', uses=True, cond='An enemy within your reach drops to 0 Hit Points: regain one expended Hit Point Die')
with F('juggernaut/mutant/mutation-unleashed-14.yml') as f:
    x = next(iter(f.acts.values())); x['name'] = 'Sanity Shred'; x['activation'].update(type='special', condition='A creature Frightened or Grappled by you starts its turn')
with F('juggernaut/mutant/warping-form-10.yml') as f:
    x = next(v for v in f.acts.values() if not v.get('name') or v['name'].startswith('Sprouted'))
    x['name'] = 'Sprouted Appendage: Extra Damage'; x['activation'].update(type='special', condition='Damage option hits')
    f.add('save', 'Caustic Secretions: Exhaustion', save='con', dc='str', cond='When you damage a creature with your secretions (max 1 Exhaustion level)')
# ---------- Machinist
def unnamed(f, name, act=None, cond=None):
    x = next((v for v in f.acts.values() if not v.get('name')), None) or f.a(name)
    x['name'] = name
    if act: x['activation']['type'] = act
    if cond is not None: x['activation']['condition'] = cond
    return x
with F('machinist/boomdoctor/experimental-composition-3.yml') as f:
    f.uses('max(1, @abilities.int.mod)', 'lr', extra=[{'period': 'sr', 'type': 'formula', 'formula': '1'}])
    f.a('Impromptu Bomb')['activation']['type'] = 'bonus'
    x = f.add('utility', 'Regain Composition (Spell Slot)', 'none'); x['consumption'] = copy.deepcopy(SLOT_RESTORE)
with F('machinist/boomdoctor/ray-gun-5.yml') as f:
    f.drop('Fire Ray Gun')
    x = f.add('save', 'Fire Ray Gun', 'action', uses=True, save='dex', rng=90, cond='On a failure, roll 1d6 for the replicated spell')
    x['consumption']['targets'][0]['target'] = 'feat:experimental-composition'
with F('machinist/boomdoctor/unstable-reactions-5.yml') as f:
    unnamed(f, 'Unstable Reactions', 'special', 'Once on your turn: Machinist cantrip or Impromptu Bomb damage roll')
with F('machinist/class-features/divert-energy-7.yml') as f:
    x = unnamed(f, 'Divert Energy'); x['roll'] = {'formula': '1d6', 'name': 'Repair die', 'prompt': False, 'visible': True}
with F('machinist/class-features/rapid-repair-2.yml') as f:
    x = unnamed(f, 'Rapid Repair'); x['range'] = {'override': False, 'units': 'ft', 'value': '30', 'special': ''}
    x['roll'] = {'formula': '1d6', 'name': 'Repair dice (+Int each for non-creatures)', 'prompt': True, 'visible': True}
with F('machinist/class-features/repair-recharge-14.yml') as f:
    unnamed(f, 'Repair Recharge', 'special', 'When you finish a Short Rest: regain all expended repair dice')
with F('machinist/class-features/specialist-expansion-10.yml') as f:
    unnamed(f, 'Armory: Extra Force Damage', 'special', 'Once on each of your turns when you hit with a weapon attack')
    f.add('damage', 'Hypertech: Spell Damage Bonus', cond='One damage roll of a Machinist spell', dmg=[P(formula='@abilities.int.mod', types=[])])
with F('machinist/gravgunner/singularity-cannon-3.yml') as f:
    f.a('Disruptor Beam')['damage']['parts'] = [P(formula=lvl('machinist', [10], 8).replace('(1 +', '(2 +'), types=['force'])]
    f.a('Graviton Forcefield')['healing'].update({'custom': {'enabled': True, 'formula': '(2 + min(1, floor(@classes.machinist.levels / 10)))d8 + @abilities.int.mod'}})
with F('machinist/hypertech-schematics/robotic-ferocity-accelerator.yml') as f:
    unnamed(f, 'Command Assistant to Attack')
with F('machinist/hypertech-schematics/antigrav-generator.yml') as f:
    unnamed(f, 'Antigrav Flight (1 charge)')
with F('machinist/riveter/rivet-turrets-3.yml') as f:
    unnamed(f, 'Deploy Turret')
    f.uses('max(1, @abilities.int.mod)', 'lr', extra=[{'period': 'sr', 'type': 'formula', 'formula': '1'}])
    x = f.add('utility', 'Restore Use (Spell Slot)', 'none'); x['consumption'] = copy.deepcopy(SLOT_RESTORE)
# ---------- Primalist / Oracle
with F('oracle/voidcaller/abyssal-maw-17.yml') as fm, F('primalist/hivemind/cacophonous-swarm-3.yml') as f:
    h = fm.sy['description']['value']; i = h.find('<p><strong>Protective Swarm')
    if i > 0:
        fm.sy['description']['value'] = h[:i]
        if 'Protective Swarm' not in f.sy['description']['value']: f.sy['description']['value'] += h[i:]
    old = next(v for v in f.acts.values() if v.get('name', '').startswith('Cacophonous Swarm (1d6)') or v.get('name', '').startswith('Ravenous Swarm (1d6)'))
    effs = [e['_id'] for e in old['effects']]
    f.drop('Cacophonous Swarm (', 'Ravenous Swarm (')
    eid = f.effect('Protective Swarm', [('system.attributes.ac.bonus', 'add', '1 + min(1, floor(@classes.primalist.levels / 10))')], dur={'value': 10, 'units': 'minutes', 'expiry': None, 'expired': False})
    x = f.a('Manifest Swarm'); x['target']['template'].update(type='', size=''); x['effects'] = [{'_id': eid, 'riders': {'activity': [], 'effect': [], 'item': []}}]
    x['target']['affects'] = {'choice': False, 'count': '', 'type': 'self'}
    f.add('save', 'Ravenous Swarm (1d6)', 'bonus', save='con', rng=30, dmg=[P(1, 6, ['necrotic'])], effects=effs, cond='When you manifest the swarm, and as a Bonus Action on later turns')
    f.add('save', 'Ravenous Swarm (2d6, Tide of Discord)', 'bonus', save='con', rng=60, dmg=[P(2, 6, ['necrotic'])], effects=effs, cond='Swarming Corruption')
with F('oracle/harmonious/flow-of-energy-6.yml') as f:
    f.a('Flow of Energy')['damage']['parts'][0]['custom']['formula'] = '@classes.oracle.levels'
with F('primalist/primal-aspects/flier.yml') as f:
    e = f.d['effects'][0]; e['name'] = 'Flier'; e['system']['changes'][0].update(value='40', type='upgrade')
    f.effect('Flier (Speed halved, Fly 80)', [('system.attributes.movement.speeds.fly', 'upgrade', 80), ('system.attributes.movement.speeds.walk', 'multiply', 0.5)], transfer=True)
    f.d['effects'][-1]['disabled'] = True
with F('primalist/worldspeaker/planetary-embodiment-3.yml') as f:
    f.ren('Defiled', 'Unnatural')
    for e in f.d['effects']: e['name'] = e['name'].replace('Defiled', 'Unnatural')
with F('primalist/xenotrainer/metamorphosis-6.yml') as f:
    f.uses(2, 'lr'); f.a('Switch Out')['consumption']['targets'] = [{'type': 'itemUses', 'value': '1', 'target': '', 'scaling': {}}]
with F('primalist/worldspeaker/world-bond-3.yml') as f:
    for e in f.d['effects']: e['name'] = e['name'].replace('Defiled', 'Unnatural'); e['description'] = (e.get('description') or '').replace('Defiled', 'Unnatural')
# ---------- Scoundrel
SR1 = [{'period': 'sr', 'type': 'formula', 'formula': '1'}]
AUSE = lambda: {'spent': 0, 'max': '1', 'recovery': [{'period': 'lr', 'type': 'recoverAll'}]}
with F('scoundrel/class-features/cheating-is-trying-9.yml') as f:
    x = unnamed(f, 'Cheating is Trying', 'special', 'Once on your turn when you use a Dirty Trick option'); x['roll'] = {'formula': '1d6', 'name': 'Cheap Shot cost reduced by', 'prompt': False, 'visible': True}
    f.uses('max(1, @abilities.dex.mod)', 'lr', extra=SR1)
with F('scoundrel/echo/afterimage-3.yml') as f:
    f.drop('Try Again'); f.uses('', '')
    f.effect('Prescient Glimpse', [('system.attributes.init.roll.mode', 'add', 1)], transfer=True)
with F('scoundrel/echo/temporal-rewind-6.yml') as f:
    f.add('damage', 'Temporal Rewind: Echo Strike', cond='Next hit before the end of your next turn, if you have an echo', dmg=[P(1, 8, ['force'])])
with F('scoundrel/echo/timeline-echo-3.yml') as f:
    x = unnamed(f, 'Try Again', 'reaction', 'You fail a D20 Test while the echo is within 30 ft: reroll, use the higher roll'); x['consumption']['targets'] = []
    f.uses(1, 'sr'); f.add('utility', 'Create Echo', 'bonus', uses=True, rng=30)
with F('scoundrel/operative/contingency-plan-17.yml') as f:
    f.uses('', '')
    for x in f.acts.values(): x['uses'] = AUSE(); x['consumption']['targets'] = [{'type': 'activityUses', 'value': '1', 'target': '', 'scaling': {}}]
with F('scoundrel/operative/elimination-expert-3.yml') as f:
    f.drop('Gadget Savvy'); f.uses('max(1, @abilities.dex.mod)', 'lr', extra=SR1)
    f.add('utility', 'Cold Precision', uses=True, cond='Hit: also activate Sap. Miss: activate Graze')
    f.add('damage', 'Cold Precision: Graze (1d6 + mod)', cond='Miss with a weapon that already has Graze', dmg=[P(1, 6, [], bonus='@mod')])
with F('scoundrel/operative/smooth-operator-3.yml') as f:
    f.drop('One Shot, One Kill'); f.uses('', ''); f.d['effects'] = [e for e in f.d['effects'] if e['name'] != 'Overwatch']
    f.add('utility', 'Gadget Savvy', 'bonus', cond='Take the Utilize action, or the Magic action to use a magic item')
with F('scoundrel/quickdraw/deadeye-3.yml') as f:
    x = f.a('Shoot First'); x['consumption']['targets'] = []; x['uses'] = {'spent': 0, 'max': '', 'recovery': []}
# ---------- Soldier: Trooper
with F('soldier/trooper/tactical-leader-3.yml') as f:
    f.uses(2, 'sr')
with F('soldier/trooper/shifting-tactics-7.yml') as f:
    f.drop('Bolster Morale', 'Counterattack', 'Medevac', 'Vault Over')
    f.add('utility', 'Coordinate: Help', 'special', cond='Part of the Bonus Action to enter or use a Formation')
    x = f.add('utility', 'Fluid Command', 'bonus', cond='While in a Formation: switch Formation for the remaining duration')
    x['uses'] = AUSE(); x['uses']['recovery'] = [{'period': 'sr', 'type': 'recoverAll'}]; x['consumption']['targets'] = [{'type': 'activityUses', 'value': '1', 'target': '', 'scaling': {}}]
with F('soldier/trooper/tactical-commander-10.yml') as f:
    f.drop('Bombard', 'Secure the Area')
    x = f.add('utility', 'Counterattack', 'reaction', rng=30, cond='A creature damages you or an ally in your aura'); x['roll'] = {'formula': '1d8', 'name': 'Damage reduced', 'prompt': False, 'visible': True}
with F('soldier/trooper/lead-from-the-front-15.yml') as f:
    f.drop('Regain Tactical Die', 'Create Diversion', 'Cut Them Off')
    x = f.add('utility', 'Bombard', cond='A creature succeeds on a Dex save caused by you or an ally in your aura'); x['roll'] = {'formula': '1d8', 'name': 'Subtract', 'prompt': False, 'visible': True}
    f.add('utility', 'Iron Morale', 'bonus', rng=30, cond='Target repeats its save against Charmed, Frightened or Stunned')
with F('soldier/trooper/unified-formation-18.yml') as f:
    x = unnamed(f, 'All-Out Attack', 'special', 'When you enter a Formation, or as a Bonus Action later: you and allies in your aura can make one attack (Reaction)')
    x['roll'] = {'formula': '1d10', 'name': 'Ally bonus (attack or damage)', 'prompt': False, 'visible': True}
# ---------- Soldier: Nanomedic
NC = lambda n: {'type': 'itemUses', 'value': str(n), 'target': 'feat:nanite-cluster', 'scaling': {}}
with F('soldier/nanomedic/nanite-cluster-3.yml') as f:
    f.uses('10 * @classes.soldier.levels', 'lr')
    for o, n in (('Nanite Medicine: Heal', 'Medical Nanites: Heal'), ('Nano-Stim', 'Nano-Stim: Temporary Hit Points')):
        x = f.ren(o, n); x['activation'].update(type='bonus', condition='Or in place of an attack when you take the Attack action')
    f.ren('Cure Poisoned', 'Medical Nanites: Cure Poisoned (5 HP)')['activation']['type'] = 'bonus'
    f.drop('Lingering Nanites', 'Rapid Replenishment')
    x = f.ren('Sustaining Swarm', 'Sustaining Cluster (+15 HP)'); x['consumption']['targets'] = [{'type': 'itemUses', 'value': '-15', 'target': '', 'scaling': {}}]
    eid = f.effect('Nanite Erosion: Poisoned', statuses=['poisoned'], dur={'value': 1, 'units': 'rounds', 'expiry': 'turnStart', 'expired': False})
    x = f.add('damage', 'Nanite Erosion (5 HP)', uses=True, rng=30, cond='When you hit a creature within 30 ft with an attack roll', dmg=[P(1, 10, ['necrotic'])]); x['consumption']['targets'][0]['value'] = '5'
    x = f.add('utility', 'Nanite Erosion: Poisoned (5 HP)', uses=True, rng=30, effects=[eid], cond='Instead of the damage'); x['consumption']['targets'][0]['value'] = '5'
with F('soldier/nanomedic/infectious-intervention-15.yml') as fi, F('soldier/nanomedic/surgical-cluster-7.yml') as f:
    rev = next((v for v in fi.acts.values() if v['type'] == 'cast'), None)
    fi.sy['activities'] = {}; fi.uses('', '')
    fi.add('utility', 'Infectious Intervention', cond='Up to two creatures within 10 ft of the target regain the same HP or take the same Necrotic damage')
    if rev:
        rev = copy.deepcopy(rev); rev['name'] = 'Resuscitation Cluster (Revivify)'; f.acts[rev['_id']] = rev
    f.uses(1, 'lr')
    eid = f.effect('Ocular Invasive: Blinded', statuses=['blinded'], dur={'value': 1, 'units': 'rounds', 'expiry': 'turnStart', 'expired': False})
    x = f.add('utility', 'Ocular Invasive (13 HP)', effects=[eid], cond='When you use Nanite Erosion'); x['consumption']['targets'] = [NC(13)]
with F('soldier/nanomedic/lingering-nanites-7.yml') as f:
    unnamed(f, 'Tissue Inhibitor', 'special', 'Start of the target’s next turn after Nanite Erosion')
    x = f.add('heal', 'Regeneration Stim', cond='Start of the target’s next turn after Medical Nanites (it expends a Hit Point Die)', heal={'number': None, 'denomination': None, 'bonus': '', 'types': ['healing'], 'custom': {'enabled': True, 'formula': '1d10'}, 'scaling': {'mode': '', 'number': None, 'formula': ''}})
with F('soldier/nanomedic/exponential-replication-18.yml') as f:
    x = unnamed(f, 'Restoring Cloud', 'action'); x['range'] = {'override': False, 'units': 'ft', 'value': '60', 'special': ''}
with F('soldier/nanomedic/doctor-of-war-3.yml') as f:
    unnamed(f, 'Field Dressing: Use Med Pack', 'bonus')
with F('soldier/nanomedic/nanite-replication-10.yml') as f:
    pass
# ---------- Soldier: Exomech
with F('soldier/exomech/mobile-frame-10.yml') as f:
    f.drop('Compression Form'); f.d['effects'] = [e for e in f.d['effects'] if e['name'] != 'Compression Form']
    f.uses(1, 'lr')
    eid = f.effect('Overcharged Jets', [('system.attributes.movement.speeds.fly', 'upgrade', 60)], dur={'value': 1, 'units': 'minutes', 'expiry': None, 'expired': False})
    x = f.add('utility', 'Overcharged Jets', 'bonus', uses=True, effects=[eid], cond='When you activate Exomech Transformation, or as a Bonus Action while active')
    x['target']['affects'] = {'choice': False, 'count': '', 'type': 'self'}
with F('soldier/exomech/experimental-systems-7.yml') as f:
    f.uses('', '')
    for x in f.acts.values(): x['consumption']['targets'] = []
    x = f.a('Mortar: Micro Rockets'); x['uses'] = {'spent': 0, 'max': '@prof', 'recovery': [{'period': 'lr', 'type': 'recoverAll'}]}
    x['consumption']['targets'] = [{'type': 'activityUses', 'value': '1', 'target': '', 'scaling': {}}]
    x['target']['template'].update(type='sphere', size='20')
# ---------- Gridrunner: Cybertronic
with F('gridrunner/cybertronic/hardlight-armory-3.yml') as f: unnamed(f, 'Create Digital Arsenal')
with F('gridrunner/cybertronic/ride-the-light-3.yml') as f: unnamed(f, 'Relentless Ride (free)')
with F('gridrunner/cybertronic/extra-attack-6.yml') as f: f.sy['activities'] = {}
with F('gridrunner/cybertronic/gridline-trail-6.yml') as f:
    x = unnamed(f, 'Gridline Trail', 'special', 'Move within 5 ft of an enemy while Hardlight Armory is active (once per turn per creature)')
    x['damage']['parts'] = [P(formula=lvl('gridrunner', [10], 6), types=['lightning'])]
with F('gridrunner/cybertronic/upgrade-algorithm-10.yml') as f:
    x = unnamed(f, 'Dancing Edge: Gridblade Attack', 'bonus'); x['uses'] = {'spent': 0, 'max': 'max(1, @abilities.int.mod)', 'recovery': [{'period': 'lr', 'type': 'recoverAll'}]}
    x['consumption']['targets'] = [{'type': 'activityUses', 'value': '1', 'target': '', 'scaling': {}}]
# ---------- Tracer
with F('tracer/x-agent/top-secret-clearance-7.yml') as f: f.ren('Occult Scouring', 'Esoteric Revelation (1d8)')
with F('tracer/bloodhound/sniff-em-out-11.yml') as f:
    base = f.a('Locate Creature')
    for n, u in (('Locate Object', 'Compendium.dnd5e.spells24.Item.phbsplLocateObje'), ('See Invisibility', 'Compendium.dnd5e.spells24.Item.phbsplSeeInvisib')):
        if not any(v.get('name') == n for v in f.acts.values()):
            x = copy.deepcopy(base); x['_id'] = mkid(f'pt2:{f.id}:{n}'); x['name'] = n; x['spell']['uuid'] = u; f.acts[x['_id']] = x
with F('tracer/powertech/mark-iii-armor-15.yml') as f:
    f.drop('Reinforced Plating (Stoneskin)', 'Reinforced Plating: Radiant')
    f.d['effects'] = [e for e in f.d['effects'] if e['name'] != 'Reinforced Plating']
    eid = f.effect('Reinforced Plating', [('system.traits.dr.value', 'add', t) for t in ('bludgeoning', 'piercing', 'radiant', 'slashing')], dur={'value': 1, 'units': 'minutes', 'expiry': None, 'expired': False})
    x = f.add('utility', 'Reinforced Plating', 'action', uses=True, effects=[eid]); x['target']['affects'] = {'choice': False, 'count': '', 'type': 'self'}
with F('soldier/exomech/perfected-exomech-15.yml') as f:
    f.uses('', ''); f.sy['activities'] = {}
    f.add('damage', 'Comet: Rush Damage', cond='Moving within 5 ft of an enemy during Experimental Systems movement (once per creature)', dmg=[P(formula='max(@abilities.str.mod, @abilities.dex.mod)', types=['bludgeoning'])])
