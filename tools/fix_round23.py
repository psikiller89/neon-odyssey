"""v0.8.4: Augmented Intuition handled by script (Strength for listed skills during Surge); Heroic Alter-Ego is a marker effect (adds Deception/Persuasion)."""
import os, yaml
R = os.path.expanduser('~/work/neon-odyssey/packs/_source/features/juggernaut/')
def fix(f, fn):
    d = yaml.safe_load(open(R + f)); fn(d)
    yaml.safe_dump(d, open(R + f, 'w'), sort_keys=False, allow_unicode=True, width=200); print('ok', d['name'])
def ai(d):
    d['effects'] = [e for e in d['effects'] if e['name'] != 'Primal Knowledge']
    v = d['system']['description']['value']
    if 'Foundry:' not in v:
        d['system']['description']['value'] = v + '<p><em>Foundry:</em> while Surge is active, these skill checks roll with Strength automatically when your Strength modifier is higher. You can still pick another ability in the roll window.</p>'
def ctp(d):
    for e in d['effects']:
        if e['name'] == 'Heroic Alter-Ego': e['system']['changes'] = []
fix('class-features/augmented-intuition-3.yml', ai)
fix('eternal/call-the-power-3.yml', ctp)
