"""gather_messer.py HERE : packs solved Langes Messer guards, moves, routes, action plans, fingers, and two-man plays into stage/bake/in/messer.json and fingers.json. Run from oscar/meyer/motion with OSCAR_WORK set."""
import json, os, sys
from pathlib import Path

sys.path.insert(0, '.')
import messer_flow as mf
import messer_flow_page as mfp
import messer_flow_store as mfs

here = Path(sys.argv[1]) / 'bake' / 'in'
here.mkdir(parents=True, exist_ok=True)

# Restore from git-tracked solved/flow_messer.jsonl if work/messer_flow isn't populated yet
if not (mf.FLOW / 'stations.json').exists() and mfs.STORE.exists():
    mfs.restore()

S = mf.stations()
m = mfp.moves()
routes = mfp.routes(m)
tight = json.load(open(mf.FLOW / 'tight.json')) if (mf.FLOW / 'tight.json').exists() else {}

# Canonical Messer strike/action table: action -> preferred list of direct strike moves
ACTION_MOVES = {
    'zornhau':       ['Luginsland-SchrankhutL', 'Wacht-SchrankhutL', 'Luginsland-EberL'],
    'wecker':        ['SchrankhutR-StierL', 'EberR-StierL', 'Luginsland-StierL'],
    'entrusthau':    ['SchrankhutL-StierR', 'Bastei-StierR', 'EberL-StierR'],
    'zwinger':       ['Bastei-StierL', 'SchrankhutL-LangerOrt'],
    'geferhau':      ['Luginsland-EberR', 'Luginsland-SchrankhutR', 'Luginsland-Bastei'],
    'wincker':       ['StierR-StierL', 'StierL-StierR', 'StierR-EberL', 'StierL-EberR'],
    'oberhau':       ['StierR-Bastei', 'StierL-Bastei', 'Wacht-LangerOrt', 'Luginsland-LangerOrt', 'StierR-SchrankhutL', 'StierL-SchrankhutR'],
    'unterhau':      ['Bastei-Luginsland', 'BasteiL-Luginsland', 'EberR-Luginsland', 'EberL-Luginsland', 'SchrankhutR-Luginsland', 'SchrankhutL-Luginsland'],
    'mittelhau':     ['BasteiL-EberL', 'Wacht-EberL'],
    'thrust':        ['EberR-LangerOrt', 'Bastei-LangerOrt', 'BasteiL-LangerOrt', 'EberL-LangerOrt', 'StierR-LangerOrt', 'StierL-LangerOrt', 'SchrankhutR-LangerOrt', 'HangenderOrt-LangerOrt'],
    'back':          ['LangerOrt-SchrankhutR-back', 'LangerOrt-BasteiL-back', 'LangerOrt-EberR-back', 'LangerOrt-StierL-back', 'EberR-Bastei-back', 'StierR-SchrankhutR-back'],
    'umschlagen':    ['HangenderOrt-StierL'],
    'schnitt':       ['HangenderOrt-EberL'],
    'fehlen':        ['Wacht-EberR'],
    'durchwechseln': ['Sprechfenster-LangerOrt'],
    'abnehmen':      ['Sprechfenster-StierL'],
    'halbmesser':    ['GewappneteHand-LangerOrt'],
}


def step_to(a, b):
    if a == b:
        return []
    if f'{a}-{b}' in m:
        return [f'{a}-{b}']
    if f'{a}-{b}-back' in m:
        return [f'{a}-{b}-back']
    return routes[f'{a}-{b}']


def plan_actions():
    plan = {}
    for act, choices in ACTION_MOVES.items():
        valid = [c for c in choices if c in m]
        assert valid, f'No solved moves for messer action {act}'
        plan[act] = {}
        for g in mf.GUARDS:
            direct = next((c for c in valid if m[c]['from'] == g), None)
            if direct:
                plan[act][g] = [direct]
            else:
                best = None
                for c in valid:
                    s = m[c]['from']
                    pre = step_to(g, s)
                    cost = sum(m[x]['length'] for x in pre) + m[c]['length']
                    if best is None or cost < best[0]:
                        best = (cost, pre + [c])
                plan[act][g] = best[1]
    return plan


guards_out = {
    k: dict(
        side='left' if mf.lead(p) == 'L' else 'right',
        source=mf.GUARD_SPECS[k]['folio'],
        data=mfp.pack_messer([p, p]),
    )
    for k, p in S.items()
}

plan = plan_actions()
json.dump(
    dict(weapon='messer', fps=mf.FPS, guards=guards_out, moves=m, routes=routes, plan=plan, tight=tight),
    open(here / 'messer.json', 'w'),
)

# Merge Messer fingers into bake/in/fingers.json (check both man/fingers.json and fingers.json)
f_src = next((p for p in (mf.FLOW / 'man' / 'fingers.json', mf.FLOW / 'fingers.json') if p.exists()), None)
f_dst = here / 'fingers.json'
if f_src is None:
    sys.exit(f'No Messer fingers. Run in oscar/meyer/motion: OSCAR_FLOW_WORK={mf.FLOW} Blender -b --factory-startup -P guards/man.py -- man glb')
old = json.load(open(f_dst)) if f_dst.exists() else {}
json.dump({**old, **json.load(open(f_src))}, open(f_dst, 'w'))

# Also pack two-man Messer plays via pair.py when present in OSCAR_WORK
work = Path(os.environ.get('OSCAR_WORK', os.path.expanduser('~/Library/Caches/oscar-motion/work')))
MESSER_PLAYS = ['messer_oberhau_bind-a', 'messer_bastei_winden-a', 'messer_hauptstueck-a']
HELD_BACK = [
    'messer_leckuechner_counter-a', 'messer_sources-a', 'messer_unterhau_thrust-a',
    'messer_kal_thrust-a', 'messer_uebergreyffen-a',
]
for name in HELD_BACK:
    (here / f'{name}.json').unlink(missing_ok=True)
    (here.parents[1] / 'data' / f'{name}.dat').unlink(missing_ok=True)
sys.path.insert(0, str(Path(sys.argv[1]) / 'bake'))
import pair as pair_mod
pair_mod.OUT = here
packed_plays = 0
for name in MESSER_PLAYS:
    if (work / name / f'{name}.glb').exists() and (work / name / 'physics.json').exists():
        pair_mod.pair(work, name)
        packed_plays += 1

print(len(m), 'messer moves,', len(S), 'guards,', len(routes), 'routes,', len(plan), 'actions,', packed_plays, 'two-man plays gathered')
