"""messer_steps.py [NAME ...] | save | restore : Lecküchner's footwork with the Messer in the long point, solved with the tools of messer_flow.py and acts.py.
The right foot in front is LangerOrt, the left foot in front Sprechfenster. Results: work/messer_steps/NAME.json, 30 poses a second; save and restore keep them in solved/messer_steps.jsonl."""
import json, math, multiprocessing as mp, os, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
import torch
import messer_flow as mf
sys.modules['flow'] = mf
import acts
import grip

OUT = mf.WORK / 'messer_steps'
STORE = mf.HERE / 'solved' / 'messer_steps.jsonl'
R, L = 'LangerOrt', 'Sprechfenster'
STEPS = dict(
    messer_pass=('plan', L, R, False, 0.), messer_pass_other=('plan', R, L, False, 0.),
    messer_back=('plan', R, L, True, 0.), messer_back_other=('plan', L, R, True, 0.),
    messer_spring=('plan', L, R, False, -.45), messer_spring_other=('plan', R, L, False, .45),
    messer_follow=('feet', R, [('R', .18, .54, .45, 0, 0), ('L', .56, .92, .45, 0, 0)], 1.2, 0),
    messer_round=('feet', R, [('R', .18, .56, .10, -.40, 5), ('L', .66, 1.18, .174, -1.129, 25), ('R', 1.28, 1.62, .236, -.731, 25)], 1.95, 25),
)
SPREAD = dict(narrow=(-50, 0, 50), wide=(-75, -50, -25, 0, 25, 50, 75), none=())
WAYS = [(w, 0, out) for w in (0, 1, 3) for out in (0., .12)]

plain = mf.possible
def clear_of_the_arm(q, add, quick=False, arm=''):
    if len(q['pel']) > 1:
        for v in grip.beside(q, True, .004, grip.MESSER):
            add('through', (v / .006) ** 2 + v / .006, 1.5)
    return plain(q, add, quick, arm)
mf.possible = clear_of_the_arm

def after(m, o, A, B):
    """the standing foot stays until the other has landed, then follows"""
    s, f1 = m['stay'], m['foot'][1]
    n = m['n'] + round(.42 * mf.FPS)
    o = {k: torch.cat([v, v[-1:].expand(n - m['n'], *v.shape[1:])]) for k, v in o.items()}
    t = torch.arange(n) / mf.FPS
    PA, PB, j = mf.pull(A), mf.pull(B), 'RL'.index(s)
    a, b = PA['ball' + s], PB['ball' + s] + mf.T_(m['shift'][:2])
    f0, f1 = f1 + .02, f1 + .40
    u = mf.ramp(t, f0, f1)
    arc = mf.ramp(t, f0 - .05, f0 + .13) * (1 - mf.ramp(t, f1 - .13, f1 + .05))
    o['ball' + s] = a + (b - a) * u[:, None]
    o['air' + s] = PA['air' + s] + (PB['air' + s] - PA['air' + s]) * u + arc * .045
    o['fy' + s] = PA['fy' + s] + mf.wrap(float(PB['fy' + s] - PA['fy' + s])) * u
    lf = o['lf'].clone()
    lf[:, j] = PA['lf'][j] + (PB['lf'][j] - PA['lf'][j]) * u + torch.sin(math.pi * u) * (1 - u) * mf.rad(24)
    o['lf'] = lf
    o = {k: v.float() for k, v in o.items()}
    m.update(n=n, T=(n - 1) / mf.FPS, foot=[m['foot'][0], f1])
    m['weight'] = [0., acts.carry_him(o, n)]
    return m, o, t

def begun(name, slow, way):
    how, *k = STEPS[name]
    S = mf.stations()
    if how == 'plan':
        a, b, back, dy = k
        mf.STRIKES[(a, b)] = ('change', name, 1, None, dy)
        m, o, t = mf.plan(a, b, S[a], S[b], back, *way, False, slow)
        if dy:
            m, o, t = after(m, o, S[a], S[b])
        return S[a], S[b], m, o, t
    a, moves, T, turn = k
    A, B, m, o, t = acts.footwork(name, a, moves, T, turn, slow=slow)
    m['weight'] = [0., acts.carry_him(o, m['n'])]
    return A, B, m, o, t

def solve(job):
    name, slow, way, spread = job
    t0 = time.time()
    A, B, m, o, t = begun(name, slow, way)
    d0 = mf.search(o, m['n'], SPREAD[spread])[0] if SPREAD[spread] else None
    m, M, E = mf.move(m['from'], m['to'], A, B, m, o, t, d0, 420)
    f = mf.test(dict(name=name, trim=[0, len(M) - 1], fps=mf.FPS, men=[M]), deep=9)[0] or mf.played(name, m, M)
    return name, len(f) * 1000 + sum(E.values()), m, M, f, {k: round(v, 1) for k, v in E.items() if v >= 1}, [slow, way, spread], round(time.time() - t0)

def run(names):
    OUT.mkdir(parents=True, exist_ok=True)
    J = [(n, slow, way, spread) for n in names for slow in ((1.12,) if STEPS[n][0] == 'plan' else (1., 1.12)) for way in (WAYS if STEPS[n][0] == 'plan' else WAYS[:1]) for spread in SPREAD if way == WAYS[0] or spread == 'wide']
    best = {}
    with ProcessPoolExecutor(int(os.environ.get('POOL', 8)), mp_context=mp.get_context('spawn')) as P:
        for x in as_completed([P.submit(solve, j) for j in J]):
            name, c, m, M, f, E, how, took = x.result()
            print(f'{name:20s} {c:7.0f} {len(f)} faults {E} {how} {took} s' + ''.join('\n      ' + y for y in f[:3]), flush=True)
            if c < best.get(name, 1e9):
                best[name] = c
                plan = {k: v.tolist() if hasattr(v, 'tolist') else v for k, v in m.items()}
                json.dump(dict(name=name, weapon='messer', cost=c, plan=plan, how=how, faults_text=f, fps=mf.FPS, trim=[0, len(M) - 1], men=[M]), open(OUT / f'{name}.json', 'w'))
    print('kept', {k: round(v) for k, v in best.items()})

def packed():
    out = {}
    for name in STEPS:
        x = json.load(open(OUT / f'{name}.json'))
        assert not x['faults_text'], name
        p = x['plan']
        out[name] = dict(kind='change', step=p['step'], length=p['T'], shift=p['shift'], data=mf.pack_messer(x['men'][0]), **{'from': p['from'], 'to': p['to']})
        if 'moves' in p:
            out[name].update(moves=p['moves'], turn=p['turn'])
    return out

def restore():
    OUT.mkdir(parents=True, exist_ok=True)
    for y in open(STORE):
        (OUT / f"{json.loads(y)['name']}.json").write_text(y)

if __name__ == '__main__':
    av = sys.argv[1:]
    if av == ['save']:
        STORE.write_text(''.join(json.dumps(acts.ROUGH(json.load(open(OUT / f'{n}.json'))), separators=(',', ':')) + '\n' for n in STEPS))
        print(round(STORE.stat().st_size / 1e6, 1), 'MB saved')
    elif av == ['restore']:
        restore()
    else:
        run(av or list(STEPS))
