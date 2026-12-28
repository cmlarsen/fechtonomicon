"""messer_flow_page.py OUT : packs solved Langes Messer guard stations and moves into OUT/data/moves.js for the interactive 3D Messer flow lexicon."""
import json, sys
from pathlib import Path
import numpy as np
from messer_flow import *

CURATED_SETS = [
    ['Zornhau to Left Barrier, then Zwinger to Long Point', 'Luginsland', ['Luginsland-SchrankhutL', 'SchrankhutL-LangerOrt']],
    ['Wacht Zornhau Ort, then retreat to Right Barrier', 'Wacht', ['Wacht-LangerOrt', 'LangerOrt-SchrankhutR-back']],
    ['Sprechfenster Durchwechseln thrust to Long Point', 'Sprechfenster', ['Sprechfenster-LangerOrt', 'LangerOrt-SchrankhutR-back']],
    ['Hangender Ort Umschlagen snap to Left Bull, then Oberhau', 'HangenderOrt', ['HangenderOrt-StierL', 'StierL-Bastei']],
    ['Wecker offline leap against Bull, then Oberhau to Bastion', 'SchrankhutR', ['SchrankhutR-StierL', 'StierL-Bastei']],
    ['Entrüsthau offline leap from Left Barrier to Bull', 'SchrankhutL', ['SchrankhutL-StierR', 'StierR-LangerOrt']],
    ['Left-Lead Bastei Mittelhau to Left Boar, then Stich', 'BasteiL', ['BasteiL-EberL', 'EberL-LangerOrt']],
    ['Gewappnete Hand (Half-Messer) short-point thrust', 'GewappneteHand', ['GewappneteHand-LangerOrt', 'LangerOrt-SchrankhutR-back']],
]

def leads(p, M):
    if p['kind'] not in ('cut', 'rise'): return 0
    e = p.get('edge_want', 1)
    g = lambda k: np.array([r[k] for r in M], float)
    c = g('cross') + g('Rs')[..., 2] * .55
    v = np.diff(c, axis=0); s = np.linalg.norm(v, axis=1)
    q = (v * (g('Rs')[1:, :, 0] + g('Rs')[:-1, :, 0]) / 2).sum(1) / np.maximum(s, 1e-4) * e
    if 'sweep' in p:
        t = (np.arange(len(s)) + 0.5) / FPS
        mk = (t >= p['sweep'][0]) & (t <= p['sweep'][1])
        if mk.any(): s, q = s[mk], q[mk]
    return int(e) if q[s > .65 * s.max()].mean() > .52 else 0

def moves():
    o = {}; S = stations(); valid = set(ids())
    for f in sorted(FLOW.glob('*-*.json')):
        x = json.load(open(f)); a, b = x['name'].split('-')[:2]
        if x['name'] not in valid or a not in S or b not in S: continue
        if x['faults_text'] or not x.get('judged') or x['key'] != stamp(S[a], S[b]): continue
        p = x['plan']; M = x['men'][0]
        o[x['name']] = {
            'from': p['from'], 'to': p['to'], 'kind': p['kind'], 'name': p.get('name', info(a, b)[1]),
            'step': p['step'], 'go': p['go'], 'stay': p['stay'], 'through': p['through'],
            'hit': p.get('hit'), 'length': p['T'], 'shift': p['shift'], 'edge': leads(p, M),
            'data': pack_messer(M),
        }
    return o

def routes(m):
    import heapq
    adj = {g: [] for g in GUARDS}
    for mid, mv in m.items():
        w = mv['length'] + 0.15 * (mv['step'] != 'none')
        adj[mv['from']].append((w, mid, mv['to']))
    o = {}
    for a in GUARDS:
        dist = {a: (0.0, [])}
        pq = [(0.0, a, [])]
        while pq:
            d, u, path = heapq.heappop(pq)
            if d > dist[u][0] + 1e-9: continue
            for w, mid, v in adj[u]:
                nd = d + w + (0.2 if path else 0.0)
                if v not in dist or nd < dist[v][0] - 1e-9:
                    dist[v] = (nd, path + [mid])
                    heapq.heappush(pq, (nd, v, path + [mid]))
        for b in GUARDS:
            if a == b or f'{a}-{b}' in m or f'{a}-{b}-back' in m: continue
            if b in dist and len(dist[b][1]) >= 2:
                o[f'{a}-{b}'] = dist[b][1]
    return o

if __name__ == '__main__':
    out = Path(sys.argv[1]); (out / 'data').mkdir(parents=True, exist_ok=True)
    S = stations(); m = moves(); lost = [x for x in ids() if x not in m]
    tight = json.load(open(FLOW / 'tight.json')) if (FLOW / 'tight.json').exists() else {}
    guards_out = {
        k: dict(name=GUARD_SPECS[k]['german'], english=GUARD_SPECS[k]['english'],
                folio=GUARD_SPECS[k]['folio'], lead=lead(p), data=pack_messer([p, p]))
        for k, p in S.items()
    }
    page = dict(weapon='messer', fps=FPS, guards=guards_out, moves=m, routes=routes(m), tight=tight, sets=CURATED_SETS)
    json.dump(page, open(FLOW / 'page.json', 'w'), ensure_ascii=False)
    (out / 'data' / 'moves.js').write_text('window.FLOW=' + (FLOW / 'page.json').read_text())
    print(len(m), 'messer moves on the page,', (out / 'data' / 'moves.js').stat().st_size // 1024, 'kB; routes:', len(page['routes']), '; not solved:', lost)
