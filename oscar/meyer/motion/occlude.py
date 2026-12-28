"""occlude.py NAME ... : detect which part is in front at 2D segment crossings (color continuity in Lab space)
and flag frames where depth.npz (RTMW3D) contradicts visual occlusion (suggests `front`, `nearer`, `nodepth`)."""
import json, sys
import cv2, numpy as np
from track import WORK, spec


def intersect(p0, p1, q0, q1):
    """2D segment intersection: returns (point, u, v) if segments cross inside (0.05..0.95), else None."""
    a, b = p1 - p0, q1 - q0
    det = a[0] * b[1] - a[1] * b[0]
    if abs(det) < 1e-3:
        return None
    w = q0 - p0
    u = (w[0] * b[1] - w[1] * b[0]) / det
    v = (w[0] * a[1] - w[1] * a[0]) / det
    if 0.04 <= u <= 0.96 and 0.04 <= v <= 0.96:
        return p0 + u * a, u, v
    return None


def sample_lab(lab, pt, r=1):
    H, W = lab.shape[:2]
    x, y = int(round(pt[0])), int(round(pt[1]))
    if x < r or y < r or x >= W - r or y >= H - r:
        return None
    return np.median(lab[y - r:y + r + 1, x - r:x + r + 1].reshape(-1, 3), axis=0)


def seg_color(lab, p0, p1, P, skip=12, span=26):
    """Median Lab color of a segment sampled just outside the crossing point P on both sides."""
    d = p1 - p0
    L = np.linalg.norm(d)
    if L < 10:
        return None
    u = d / L
    tP = np.dot(P - p0, u)
    cols = []
    for sgn in (-1, 1):
        for dist in (skip, (skip + span) * 0.5, span):
            t = tP + sgn * dist
            if 4 < t < L - 4:
                c = sample_lab(lab, p0 + t * u, r=1)
                if c is not None:
                    cols.append(c)
    return np.median(cols, axis=0) if cols else None


def vote_crossing(lab, p0, p1, q0, q1):
    """Return +1 if segment 1 (p0-p1) is in front of segment 2 (q0-q1), -1 if behind, 0 if ambiguous."""
    hit = intersect(p0, p1, q0, q1)
    if hit is None:
        return 0, 0.0
    P, _, _ = hit
    cP = sample_lab(lab, P, r=1)
    c1 = seg_color(lab, p0, p1, P)
    c2 = seg_color(lab, q0, q1, P)
    if cP is None or c1 is None or c2 is None:
        return 0, 0.0
    sep = float(np.linalg.norm(c1 - c2))
    if sep < 14.0:
        return 0, 0.0
    d1 = float(np.linalg.norm(cP - c1))
    d2 = float(np.linalg.norm(cP - c2))
    margin = (d2 - d1) / sep
    if abs(margin) < 0.20:
        return 0, margin
    return (1 if margin > 0 else -1), margin


def runs(votes, lo=0, min_len=2):
    out = []
    for val in (1, -1):
        ix = np.flatnonzero(votes == val)
        if not len(ix):
            continue
        for g in np.split(ix, np.flatnonzero(np.diff(ix) > 2) + 1):
            if len(g) >= min_len:
                out.append((int(g[0] + lo), int(g[-1] + lo), val, len(g)))
    return sorted(out)


def _interp_mark(mp, t, max_gap=12):
    if not mp:
        return None
    if str(t) in mp:
        return np.array(mp[str(t)], float)
    ks = sorted(int(k) for k in mp)
    lo = [k for k in ks if k < t]
    hi = [k for k in ks if k > t]
    if lo and hi and (hi[0] - lo[-1]) <= max_gap:
        a, b = lo[-1], hi[0]
        u = (t - a) / (b - a)
        return (1 - u) * np.array(mp[str(a)], float) + u * np.array(mp[str(b)], float)
    return None


def part_seg(K, B, sp, t, i, part, raw=False):
    """2D segment (p0, p1) for a named part at frame t."""
    k = K[t, i]
    if part == 'blade':
        if not raw:
            who = 'AB'[i]
            p0 = _interp_mark(sp.get(who, {}).get('cross', {}), t)
            p1 = _interp_mark(sp.get(who, {}).get('tip', {}), t)
            if p0 is not None and p1 is not None:
                return p0, p1
        if B[t, i, 4] > 0.25:
            return B[t, i, :2].astype(float), B[t, i, 2:4].astype(float)
        return None
    if part == 'head':
        c = (k[3, :2] + k[4, :2]) / 2 if min(k[3, 2], k[4, 2]) > 0.2 else k[0, :2]
        r = max(18.0, np.linalg.norm(k[17, :2] - k[18, :2]) * 0.55)
        return c + np.array([0, -r]), c + np.array([0, r])
    mp = dict(forearmR=(8, 10), forearmL=(7, 9), upperarmR=(6, 8), upperarmL=(5, 7),
              chest=(18, 19), thighR=(12, 14), thighL=(11, 13))
    a, b = mp[part]
    if min(k[a, 2], k[b, 2]) < 0.25:
        return None
    return k[a, :2].astype(float), k[b, :2].astype(float)


def analyze(name, raw=False):
    d = WORK / name
    sp = spec(name)
    z = np.load(d / 'track.npz')
    K, B = z['K'], z['blade']
    T, n = K.shape[:2]
    lo, hi = sp.get('trim', [0, T - 1])
    K3 = np.load(d / 'depth.npz')['K3'] if (d / 'depth.npz').exists() else None
    labs = [cv2.cvtColor(cv2.imread(str(d / 'frames' / f'{t:04d}.jpg')), cv2.COLOR_BGR2LAB).astype(np.float32)
            for t in range(lo, hi + 1)]
    N = len(labs)

    checks = []
    for i in range(n):
        m = 'AB'[i]
        checks += [(f'{m}.blade', f'{m}.head'), (f'{m}.forearmR', f'{m}.head'), (f'{m}.forearmR', f'{m}.chest')]
    if n == 2:
        checks += [('A.blade', 'B.blade'), ('B.blade', 'A.upperarmL'), ('B.blade', 'A.forearmL'),
                   ('A.blade', 'B.upperarmL'), ('A.blade', 'B.forearmL')]

    front_out, nearer_out, nodepth_out = [], [], []
    print(f'== occlude: {name} (frames {lo}..{hi}{", raw track only" if raw else ""})')
    for pa, pb in checks:
        ia, sa = 'AB'.index(pa[0]), pa[2:]
        ib, sb = 'AB'.index(pb[0]), pb[2:]
        v = np.zeros(N, int)
        for k, t in enumerate(range(lo, hi + 1)):
            s1, s2 = part_seg(K, B, sp, t, ia, sa, raw), part_seg(K, B, sp, t, ib, sb, raw)
            if s1 is not None and s2 is not None:
                v[k], _ = vote_crossing(labs[k], *s1, *s2)
        # 3-frame majority smooth
        vs = v.copy()
        for k in range(1, N - 1):
            if v[k] == 0 and v[k - 1] == v[k + 1] != 0:
                vs[k] = v[k - 1]
        for a, b, sgn, cnt in runs(vs, lo):
            f_p, b_p = (pa, pb) if sgn > 0 else (pb, pa)
            print(f'  front [{a}, {b}]: {f_p} in front of {b_p} ({cnt} frames)')
            if pa == 'A.blade' and pb == 'B.blade':
                nearer_out.append([a, b, f_p[0]])
            else:
                front_out.append([a, b, f_p, b_p])
            # Cross-check against depth.npz when blade or forearmR is detected in front of own head
            if K3 is not None and f_p[0] == b_p[0] and b_p.endswith('.head') and f_p.endswith(('blade', 'forearmR')):
                i = 'AB'.index(f_p[0])
                dz = K3[a:b + 1, i, 10, 2] - K3[a:b + 1, i, 6, 2]
                if float(np.median(dz)) > 0.12:
                    print(f'  NODEPTH [{a}, {b}, "{f_p[0]}"]: occlusion sees {f_p} IN FRONT of {b_p}, '
                          f'but depth.npz says wrR is {np.median(dz):+.2f} m behind shR!')
                    nodepth_out.append([a, b, f_p[0]])

    out = dict(front=front_out, nearer=nearer_out, nodepth=nodepth_out)
    (d / 'occlude.json').write_text(json.dumps(out, indent=2))
    print(f'  wrote {d / "occlude.json"}')


if __name__ == '__main__':
    raw = '--raw' in sys.argv
    for a in [x for x in sys.argv[1:] if x != '--raw']:
        analyze(a, raw=raw)
