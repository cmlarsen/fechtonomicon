"""messer_flow_store.py save | restore : persists solved Langes Messer guard stations, joins, and moves in git (solved/flow_messer.jsonl) so any checkout can restore work/messer_flow in seconds."""
import base64, json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from messer_flow import FLOW, FPS, HERE, GUARD_SPECS, ids, stamp, stations
from messer_flow_page import moves, pack_messer

STORE = HERE / 'solved' / 'flow_messer.jsonl'
HOLD = ('hR', 'hL', 'tau', 'phi', 'ovR', 'ovL', 'kovR', 'kovL')
g = lambda M, k: np.array([p[k] for p in M], float)
line = lambda x: json.dumps(x, separators=(',', ':'), ensure_ascii=False)


def save():
    m = moves()
    st = json.load(open(FLOW / 'stations.json'))
    tg = json.load(open(FLOW / 'tight.json')) if (FLOW / 'tight.json').exists() else {}
    L = [line(dict(stations=st)), line(dict(tight=tg))]
    for k in sorted(m):
        x = json.load(open(FLOW / f'{k}.json'))
        M = x['men'][0]
        assert all(p[h] == M[0][h] for p in M for h in HOLD), k
        haR = np.einsum('tji,tj->ti', g(M, 'Rs'), g(M, 'haR') - g(M, 'cross'))
        haL = np.einsum('tji,tj->ti', g(M, 'Rch'), g(M, 'haL') - g(M, 'neck'))
        hands = base64.b64encode(np.round(np.concatenate([haR, haL], 1) * 5000).astype('<i2').tobytes()).decode()
        L.append(line(dict(
            name=k, key=x['key'], way=x['way'], plan=x['plan'], cost=x['cost'],
            hold={h: M[0][h] for h in HOLD}, hands=hands, data=m[k]['data'],
        )))
    SAME = ('name', 'key', 'way', 'plan', 'cost', 'hold')
    had = {x['name']: x for x in map(json.loads, STORE.read_text().splitlines()[2:])} if STORE.exists() else {}
    kept = lambda l: (y := json.loads(l), x := had.get(y.get('name')))[1] and all(x[k] == y[k] for k in SAME)
    L = L[:2] + [line(had[json.loads(l)['name']]) if kept(l) else l for l in L[2:]]
    STORE.parent.mkdir(exist_ok=True)
    STORE.write_text('\n'.join(L) + '\n')
    print(len(m), 'messer moves saved,', STORE.stat().st_size // 1024, 'kB')


def restore():
    L = [json.loads(x) for x in STORE.read_text().splitlines()]
    FLOW.mkdir(parents=True, exist_ok=True)
    for k, x in (('stations', L[0]), ('tight', L[1])):
        if not (FLOW / f'{k}.json').exists():
            json.dump(x[k], open(FLOW / f'{k}.json', 'w'))
    S = stations()
    Z = [x for x in L[2:] if not (FLOW / f"{x['name']}.json").exists()]
    if Z:
        with tempfile.NamedTemporaryFile('w', suffix='.json') as f:
            json.dump(dict(
                weapon='messer', fps=FPS,
                guards={k: dict(data=pack_messer([v['pose']] * 2)) for k, v in L[0]['stations'].items()},
                moves={x['name']: {'from': x['plan']['from'], 'to': x['plan']['to'], 'length': x['plan']['T'], 'shift': x['plan']['shift'], 'data': x['data']} for x in Z},
                tight={},
            ), f)
            f.flush()
            r = subprocess.run(['node', str(HERE / 'guards' / 'run.js'), f.name, str(FPS)],
                               input=json.dumps([dict(ids=[x['name']]) for x in Z]), capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(r.stderr[-800:])
        for x, y in zip(Z, map(json.loads, r.stdout.splitlines())):
            i = round(y['start'] * FPS)
            M = [{**p, **x['hold']} for p in y['men'][0][i:i + x['plan']['n']]]
            assert len(M) == x['plan']['n'], x['name']
            h = np.frombuffer(base64.b64decode(x['hands']), '<i2').reshape(-1, 2, 3) / 5000
            haR = np.round(g(M, 'cross') + np.einsum('tij,tj->ti', g(M, 'Rs'), h[:, 0]), 5).tolist()
            haL = np.round(g(M, 'neck') + np.einsum('tij,tj->ti', g(M, 'Rch'), h[:, 1]), 5).tolist()
            for p, vR, vL in zip(M, haR, haL):
                p['haR'] = vR; p['haL'] = vL
            json.dump(dict(
                key=x['key'], judged=True, name=x['name'], weapon='messer',
                way=x['way'], plan=x['plan'], cost=x['cost'], faults_text=[],
                fps=FPS, trim=[0, len(M) - 1], men=[M],
            ), open(FLOW / f"{x['name']}.json", 'w'))
    n = sum(1 for x in L[2:] if x['key'] == stamp(S[x['name'].split('-')[0]], S[x['name'].split('-')[1]]))
    print(len(Z), 'messer moves written,', len(L) - 2 - len(Z), 'were there;', n, 'of', len(L) - 2, 'fit present solver and stations')


if __name__ == '__main__':
    {'save': save, 'restore': restore}[sys.argv[1]]()
