"""Turn Oscar's review-page meshes into the small files the app ships.

Usage: python scripts/figure/build_data.py <oscar folder>      (needs numpy)
Reads  <oscar folder>/meyer/qa/3d/*.json, written by build.py with the option mesh3d.
Writes assets/figure/rig.json and assets/figure/poses/<pose>.json.

Nearly every part of the figure is rigid, so a pose is stored as one rotation and one position per part. Only the
parts that bend (hands, feet) keep their vertices. Run it again whenever the poses change: the rig and the poses
belong together.
"""
import base64, glob, json, os, re, sys
import numpy as np

SRC = os.path.join(sys.argv[1], 'meyer', 'qa', '3d')
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(ROOT, 'assets', 'figure')
SCALE = 2e4          # metres to int16
SOFT = 1e-3          # a part that moves more than this against itself is stored as vertices
BLADE, STEEL, GRIP, EDGE = 2, 3, 4, 5   # material numbers in build.py

raw = base64.b64decode
enc = lambda a: base64.b64encode(a.tobytes()).decode()
short = lambda a: (a * SCALE).round().astype('<i2')

wanted = sorted(set(re.findall(r"poses/(\w+)\.json", open(os.path.join(ROOT, 'src', 'figure', 'data.ts')).read())))
model = json.load(open(os.path.join(SRC, 'model.json')))
n = model['n']
tri = np.frombuffer(raw(model['i']), '<u2').reshape(-1, 3).astype(int)
mat = np.frombuffer(raw(model['k']), 'u1')
men, hilt = {}, {}
for f in sorted(glob.glob(os.path.join(SRC, '*.json'))):
    name = os.path.basename(f)[:-5]
    if name == 'model': continue
    d = json.load(open(f)); hilt[name] = d['hilt']
    for k, m in enumerate(d['men']): men[name, k] = np.frombuffer(raw(m), '<i2').reshape(-1, 3) / 1e4
missing = [w for w in wanted if (w, 0) not in men]
if missing: sys.exit(f'No mesh for {missing}')
names = list(men)

# --- connected parts, with coincident vertices welded
up = np.arange(n)
def root(x):
    while up[x] != x: up[x] = up[up[x]]; x = up[x]
    return x
for a, b, c in tri:
    a, b, c = root(a), root(b), root(c); up[b] = a; up[root(c)] = a
seen = {}
for i, v in enumerate(map(tuple, np.round(np.hstack([men[names[0]], men[names[1]]]), 4))):
    if v in seen: up[root(i)] = root(seen[v])
    else: seen[v] = i
_, part = np.unique([root(i) for i in range(n)], return_inverse=True)
N = part.max() + 1; idx = [np.where(part == c)[0] for c in range(N)]
if N > 255: sys.exit(f'{N} parts do not fit in a byte')

# --- best rotation and position of each part in each pose
rest = men[names[0]]; cen = np.array([rest[i].mean(0) for i in idx]); loc = rest - cen[part]
R = np.zeros((len(names), N, 3, 3)); T = np.zeros((len(names), N, 3)); err = np.zeros(N)
for a, nm in enumerate(names):
    for c in range(N):
        x, y = loc[idx[c]], men[nm][idx[c]]; t = y.mean(0); U, _, V = np.linalg.svd(x.T @ (y - t))
        R[a, c] = (U @ np.diag([1, 1, np.sign(np.linalg.det(U @ V))]) @ V).T; T[a, c] = t
        err[c] = max(err[c], np.abs(x @ R[a, c].T + t - y).max())
soft = [c for c in range(N) if err[c] > SOFT]
print(f'{N} parts, {len(soft)} soft, worst rigid error {max(err[c] for c in range(N) if c not in soft) * 1000:.2f} mm')

# --- joints: the point two neighbours share in every pose, kept as a tree for moving between poses
cand = []
for a in range(N):
    for b in range(a + 1, N):
        pa, pb = rest[idx[a]][::4], rest[idx[b]][::4]; D = np.linalg.norm(pa[:, None] - pb[None], axis=2)
        if D.min() > .05: continue
        i, j = np.unravel_index(D.argmin(), D.shape); g = (pa[i] + pb[j]) / 2; x0 = np.r_[g - cen[a], g - cen[b]]
        M = np.concatenate([np.hstack([R[k, a], -R[k, b]]) for k in range(len(names))]); y = (T[:, b] - T[:, a]).ravel()
        s = np.linalg.solve(M.T @ M + .3 * np.eye(6), M.T @ y + .3 * x0)
        cand.append((np.linalg.norm((M @ s - y).reshape(-1, 3), axis=1).max(), a, b, s))
grp = list(range(N)); edges = []
def g_(x):
    while grp[x] != x: x = grp[x]
    return x
for r, a, b, s in sorted(cand, key=lambda z: z[0]):
    if g_(a) != g_(b): grp[g_(a)] = g_(b); edges.append((a, b, s))
if len(edges) != N - 1: sys.exit('The parts do not form one tree')
start = max(range(N), key=lambda c: len(idx[c]) if c not in soft and not set(mat[idx[c]]) & {BLADE, STEEL, GRIP, EDGE} else 0)
tree, done = [], {start}
while len(done) < N:
    for a, b, s in edges:
        if (a in done) == (b in done): continue
        p, c, u, v = (a, b, s[:3], s[3:]) if a in done else (b, a, s[3:], s[:3])
        tree.append([int(p), int(c), *np.round(np.r_[u, v], 4).tolist()]); done.add(c)

# --- the sword in its own frame: true edge toward +x, point toward +y
bl, gr, ed = (np.where(mat == k)[0] for k in (BLADE, GRIP, EDGE))
o = rest[gr].mean(0); ax = rest[bl].mean(0) - o; ax /= np.linalg.norm(ax); along = (rest - o) @ ax
e = rest[ed].mean(0) - rest[bl].mean(0); e -= ax * (e @ ax); e /= np.linalg.norm(e)
sword = np.c_[(rest - o) @ e, along, (rest - o) @ np.cross(ax, e)]
zone = np.zeros(n, 'u1')     # 1 grip, 2 cross, 3 pommel, 4 strong, 5 weak
zone[gr] = 1
for c in range(N):
    if set(mat[idx[c]]) == {STEEL}: zone[idx[c]] = 2 if along[idx[c]].mean() > .02 else 3
blade = np.r_[bl, ed]; zone[blade] = np.where(along[blade] < (along[bl].min() + along[bl].max()) / 2, 4, 5)
sword[zone == 0] = 0
if not {1, 2, 3, 4, 5} <= set(zone): sys.exit('A sword part was not found')

def quat(m):
    k = np.array([[m[0,0]-m[1,1]-m[2,2], 0, 0, 0], [m[0,1]+m[1,0], m[1,1]-m[0,0]-m[2,2], 0, 0],
                  [m[0,2]+m[2,0], m[1,2]+m[2,1], m[2,2]-m[0,0]-m[1,1], 0], [m[2,1]-m[1,2], m[0,2]-m[2,0], m[1,0]-m[0,1], np.trace(m)]])
    return np.linalg.eigh(k / 3)[1][:, 3]

os.makedirs(OUT + '/poses', exist_ok=True)
def write(path, d):
    with open(os.path.join(OUT, path), 'w') as f: json.dump(d, f, separators=(',', ':'))
write('rig.json', dict(vertexCount=n, partCount=int(N), index=model['i'], material=model['k'], shade=model['f'], part=enc(part.astype('u1')),
                       local=enc(short(loc)), soft=soft, tree=tree, zone=enc(zone), sword=enc(short(sword))))
for f in glob.glob(OUT + '/poses/*.json'): os.remove(f)
for w in wanted:
    figs = []
    for a, (nm, k) in enumerate(names):
        if nm != w: continue
        figs.append(dict(q=np.round([quat(R[a, c]) for c in range(N)], 5).ravel().tolist(), t=np.round(T[a], 4).ravel().tolist(),
                         soft=[enc(short((men[nm, k][idx[c]] - T[a, c]) @ R[a, c])) for c in soft]))
    write(f'poses/{w}.json', dict(figures=figs))
size = lambda p: os.path.getsize(os.path.join(OUT, p)) // 1024
print(f'rig {size("rig.json")} KB, {len(wanted)} poses, {sum(size(f"poses/{w}.json") for w in wanted)} KB')
