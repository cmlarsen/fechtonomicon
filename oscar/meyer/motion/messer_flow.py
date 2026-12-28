"""messer_flow.py [stations] [A-B[-back] ...] [all] [via] [fix] : one-handed Langes Messer guards, strikes, and footwork in flow.
Built after flow.py without modifying flow.py (preserving all 255 cached longsword move hashes).
9 Lecküchner Cgm 582 (1482) stations: Luginsland, StierR, StierL, EberR, EberL, Bastei, SchrankhutR, SchrankhutL, LangerOrt.
One-handed Messer (0.75 m blade, 0.175 m pommel, 0.95 kg, Nagel on -Y) with free left hand tucked behind the back (hL='free').
Results: ~/Library/Caches/oscar-motion/work/messer_flow/ (stations.json, A-B.json)."""
import hashlib, json, math, os, sys, time
from concurrent.futures import ProcessPoolExecutor, as_completed
import multiprocessing as mp
import numpy as np, torch
from scipy.interpolate import PchipInterpolator
from scipy.spatial.transform import Rotation as Ro
from human import *
from fit import rz, rv, seg, unit, cross, mv, V, D, X, Y, Z, Grip, free_hand
from limbs import inside, gap, pos, rad
import weapon as wp

WK = wp.get('messer')
M_BLADE, M_POMMEL, M_MASS, M_COM, M_CROSS = WK['blade'], WK['pommel'], WK['mass'], WK['com'], WK['cross_half']
FLOW = Path(os.environ.get('OSCAR_MESSER_FLOW', WORK / 'messer_flow'))
HERE = Path(__file__).resolve().parent
MEY = HERE.parent
FPS = 30
np_ = lambda x: np.asarray(x, float)
T_ = lambda x: torch.tensor(np.asarray(x), dtype=D)
wrap = lambda a: (a + math.pi) % (2 * math.pi) - math.pi

# ---- 9 Lecküchner Cgm 582 (1482) guard stations (opponent at +X, fencer left +Y, up +Z)
# lead: 'L' or 'R'; yaw (deg): 0 faces +X, negative opens chest to right (natural for L lead), positive opens to left (R lead).
# cross: hilt 3D world pos (m); blade: unit direction cross->tip; edge: target long-edge (+X_s) direction.
GUARD_SPECS = dict(
    Luginsland=dict(
        german='Luginsland', english='Watchtower', lead='R', folio='Cgm 582 fol. 33r (left fig), 33v',
        pel=(0.00, 0.00, 0.84), yaw=24, lean=4,
        anR=(0.36, -0.13), anL=(-0.36, 0.13), fyR=6, fyL=58,
        cross=(0.40, -0.10, 1.70), blade=(0.64, 0.04, 0.77), edge=(0.77, 0.00, -0.64),
        wrL=(0.02, 0.21, -0.34),
    ),
    StierR=dict(
        german='Stier (rechts)', english='Bull (right)', lead='R', folio='Cgm 582 fol. 34r (right fig)',
        pel=(0.00, 0.00, 0.81), yaw=22, lean=6,
        anR=(0.36, -0.13), anL=(-0.36, 0.13), fyR=6, fyL=56,
        cross=(0.30, -0.22, 1.48), blade=(0.94, 0.14, -0.30), edge=(0.24, -0.78, 0.58),
        wrL=(0.02, 0.21, -0.34),
    ),
    StierL=dict(
        german='Stier (links)', english='Bull (left)', lead='L', folio='Cgm 582 fol. 34r (left fig)',
        pel=(0.00, 0.00, 0.81), yaw=-24, lean=6,
        anL=(0.36, 0.13), anR=(-0.36, -0.13), fyL=-6, fyR=-56,
        cross=(0.34, 0.16, 1.46), blade=(0.94, -0.18, -0.28), edge=(0.24, 0.65, 0.72),
        wrL=(0.02, 0.21, -0.34),
    ),
    EberR=dict(
        german='Eber (rechts)', english='Boar (right)', lead='L', folio='Cgm 582 fol. 33v, 35v, 198v',
        pel=(0.00, 0.00, 0.78), yaw=-30, lean=9,
        anL=(0.38, 0.13), anR=(-0.38, -0.13), fyL=-6, fyR=-58,
        cross=(0.24, -0.26, 0.88), blade=(0.92, 0.12, 0.37), edge=(0.36, -0.28, -0.89),
        wrL=(0.02, 0.21, -0.34),
    ),
    EberL=dict(
        german='Eber (links)', english='Boar (left)', lead='R', folio='Cgm 582 fol. 33v, 35v',
        pel=(0.00, 0.00, 0.78), yaw=22, lean=9,
        anR=(0.38, -0.13), anL=(-0.38, 0.13), fyR=6, fyL=58,
        cross=(0.32, 0.16, 0.90), blade=(0.91, -0.16, 0.38), edge=(-0.36, 0.38, 0.85),
        wrL=(0.02, 0.21, -0.34),
    ),
    Bastei=dict(
        german='Bastei', english='Bastion', lead='R', folio='Cgm 582 fol. 33r (right fig), 200r',
        pel=(0.00, 0.00, 0.80), yaw=22, lean=8,
        anR=(0.36, -0.13), anL=(-0.36, 0.13), fyR=6, fyL=56,
        cross=(0.44, -0.06, 0.94), blade=(0.74, 0.04, -0.67), edge=(-0.67, 0.00, -0.74),
        wrL=(0.02, 0.21, -0.34),
    ),
    SchrankhutR=dict(
        german='Schrankhut (rechts)', english='Right Barrier', lead='L', folio='Cgm 582 fol. 17v (left fig)',
        pel=(0.00, 0.00, 0.79), yaw=-34, lean=8,
        anL=(0.37, 0.13), anR=(-0.37, -0.13), fyL=-6, fyR=-58,
        cross=(0.18, -0.26, 0.88), blade=(0.50, -0.24, -0.83), edge=(-0.80, -0.26, -0.54),
        wrL=(0.02, 0.21, -0.34),
    ),
    SchrankhutL=dict(
        german='Schrankhut (links)', english='Left Barrier', lead='R', folio='Cgm 582 fol. 17r (right fig)',
        pel=(0.00, 0.00, 0.79), yaw=24, lean=8,
        anR=(0.37, -0.13), anL=(-0.37, 0.13), fyR=6, fyL=58,
        cross=(0.30, 0.18, 0.92), blade=(0.50, 0.24, -0.83), edge=(-0.80, 0.26, -0.54),
        wrL=(0.02, 0.21, -0.34),
    ),
    LangerOrt=dict(
        german='Langer Ort', english='Long Point', lead='R', folio='Cgm 582 fol. 4r, 200v; Kal 73r',
        pel=(0.02, 0.00, 0.80), yaw=20, lean=9,
        anR=(0.41, -0.12), anL=(-0.41, 0.13), fyR=4, fyL=56,
        cross=(0.66, -0.08, 1.32), blade=(0.99, 0.02, 0.12), edge=(0.12, -0.18, -0.98),
        wrL=(0.02, 0.21, -0.34),
    ),
)
GUARDS = list(GUARD_SPECS)

def turned(z, x):
    z = unit(V(*map(float, z))); x = V(*map(float, x))
    x = unit(x - z * (x * z).sum())
    return torch.stack([x, cross(z, x), z], -1)

def limb(S, W, a, b, ref, th, top=.9995):
    v = W - S; d = v.norm(dim=-1).add(1e-7); u = v / d[..., None]
    dd = d.clamp(abs(a - b) + .02, (a + b) * top)
    ca = ((a * a + dd * dd - b * b) / (2 * a * dd)).clamp(-.999999, .999999)
    p = unit(ref - u * (ref * u).sum(-1, True)); q = cross(u, p)
    n = th.cos()[..., None] * p + th.sin()[..., None] * q
    return S + a * (ca[..., None] * u + (1 - ca * ca).clamp_min(1e-9).sqrt()[..., None] * n), n, pos(d - (a + b) * top)

def swing(S, W, ref, n):
    u = unit(W - S); p = unit(ref - u * (ref * u).sum(-1, True)); q = cross(u, p)
    return torch.atan2((n * q).sum(-1), (n * p).sum(-1))

def heights(ft, a):
    c, n = a.cos()[..., None], a.sin()[..., None]
    ball = ft * (c * TOE_Y + n * TOE_Z) + Z * (c * TOE_Z - n * TOE_Y)
    heel = ft * (-c * .055 - n * ANKLE_Z) + Z * (n * .055 - c * ANKLE_Z)
    return ball, torch.maximum(TOE_F - ball[..., 2], -heel[..., 2])

def seed(n):
    """Build an initial anatomically sensible one-handed Messer pose from GUARD_SPECS[n]."""
    sp = GUARD_SPECS[n]
    gripR = Grip('handshake', 'R')
    GR, w0, zz = gripR(T_(0.72), T_(0.0))
    # Pelvis & spine facing +X rotated by yaw, leaning slightly forward toward opponent
    yaw = math.radians(sp['yaw'])
    Rp = rz(T_(yaw + math.pi / 2)) @ rv(V(-math.radians(sp['lean']), 0., 0.))
    P = T_(sp['pel'])
    R = Rp; q = P; prev = 0; Rsp = []; Jsp = []
    for z in J:
        q = q + R[:, 2] * (z - prev); prev = z
        R = R @ rv(V(math.radians(sp['lean'] * 0.25), 0., 0.))
        Rsp.append(R); Jsp.append(q)
    C = lambda v: q + mv(R, T_(v) - Z * J[2])
    Rch = R; neck = C([0, 0, NECK])
    # Head looks straight at opponent (+X)
    Rhead = rz(T_(math.pi / 2))
    headj = neck + unit(Rch[:, 2] + Rhead[:, 2]) * (HEADJ - NECK)
    head = headj + Rhead[:, 2] * (HEADC - HEADJ)
    Rs = turned(sp['blade'], sp['edge'])
    sw = T_(sp['cross'])
    tip = sw + Rs[:, 2] * M_BLADE; pom = sw - Rs[:, 2] * M_POMMEL
    o = dict(Rpel=Rp, pel=P, Rsp=Rsp, Jsp=Jsp, Rch=Rch, neck=neck, Rhead=Rhead, headj=headj, head=head,
             Rs=Rs, cross=sw, tip=tip, pommel=pom, lf=V(0., 0.))
    for j, (s, sg) in enumerate((('R', -1), ('L', 1))):
        m = V(sg, 1, 1); Rc = Rch; cl = C(T_(CLAV) * m); S = cl + mv(Rc, T_(SHO - CLAV) * m)
        o['Rcl' + s], o['cl' + s], o['sh' + s] = Rc, cl, S
        if s == 'R':
            W = sw + mv(Rs, w0); o['RhR'] = Rs @ GR; o['wrR'] = W; o['haR'] = sw + Rs[:, 2] * zz
            ref = mv(Rch, V(sg * .5, .45, -.75))
            o['elR'], o['enR'], o['ovR'] = limb(S, W, UARM, FARM, ref, T_(0.))
        else:
            W = neck + mv(Rch, T_(sp['wrL']))
            ref = mv(Rch, V(sg * .5, .45, -.75))
            o['elL'], o['enL'], o['ovL'] = limb(S, W, UARM, FARM, ref, T_(0.))
            o['wrL'] = W; o['RhL'] = free_hand(S, o['elL'], W, o['enL'], sg, V(0., 0., 0.))
            o['haL'] = W + o['RhL'][:, 1] * 0.08
        fy = math.radians(sp['fy' + s]); ft = V(math.cos(fy), math.sin(fy), 0.)
        b_, h_ = heights(ft, T_(0.))
        ax, ay = sp['an' + s]; A = V(ax, ay, float(h_))
        o['an' + s] = A; o['ft' + s] = ft; o['ball' + s] = A + b_
        o['to' + s] = A + b_ + ft * (.15 - TOE_Y) - Z * (.05 + TOE_Z)
        o['hi' + s] = P + Rp[:, 0] * sg * HIP_X
        o['kn' + s], o['kp' + s], o['kov' + s] = limb(o['hi' + s], A, THIGH, SHIN, unit(ft * .7 - Rp[:, 1]), T_(0.))
    out = {k: (o[k].tolist() if torch.is_tensor(o[k]) else o[k]) for k in TENSORS}
    out['Rsp'] = [x.tolist() for x in Rsp]; out['Jsp'] = [x.tolist() for x in Jsp]
    out.update(ovR=0., ovL=0., kovR=0., kovL=0., hR='handshake', hL='free', tau=[0.72, 0.0], phi=[0.0, 0.0])
    return out

# ---- pose <-> optimizable parameter vector (one-handed Messer: right hand on grip, left hand free in chest frame)
VEC = dict(pel=3, pt=3, s0=3, s1=3, s2=3, hd=3, clR=2, clL=2, sw=3, sr=3, roll=1, tiltR=2, wrL=3, hLa=3, eth=2, kth=2, foot=4, fy=2, lf=2, air=2)

def pull(p):
    r = {k: T_(p[k]) for k in TENSORS}; S = [T_(x) for x in p['Rsp']]; o = {}
    P = r['Rpel']; yaw = math.atan2(float(-P[1, 1]), float(-P[0, 1]))
    o['yaw'] = yaw; o['Rp'] = rz(T_(yaw + math.pi / 2)).T @ P; o['pel'] = r['pel']; a = P
    for j, q in enumerate(S): o[f'S{j}'] = a.T @ q; a = q
    o['Rhead'] = r['Rhead']; o['Rs'] = r['Rs']; o['cross'] = r['cross']; o['lf'] = r['lf']; C = r['Rch']
    for j, (s, sg) in enumerate((('R', -1), ('L', 1))):
        o['Rcl' + s] = C.T @ r['Rcl' + s]
        if s == 'R':
            o['GR'] = r['Rs'].T @ r['RhR']; o['offR'] = r['Rs'].T @ (r['wrR'] - r['cross']); o['haR'] = r['Rs'].T @ (r['haR'] - r['cross'])
        else:
            o['offL'] = C.T @ (r['wrL'] - r['neck'])
            # extract free-hand wrist angles (approx zero at rest; refined smoothly)
            o['hLa'] = V(0., 0., 0.)
        n = unit(r['el' + s] - r['sh' + s]); u = unit(r['wr' + s] - r['sh' + s])
        m = n - u * (n * u).sum(); m = unit(m) if m.norm() > .02 else r['en' + s]
        o['eth' + s] = swing(r['sh' + s], r['wr' + s], mv(C, V(sg * .5, .45, -.75)), m)
        ft = unit(r['ft' + s]); o['fy' + s] = T_(math.atan2(float(ft[1]), float(ft[0])))
        b_, h_ = heights(ft, r['lf'][j]); o['ball' + s] = (r['an' + s] + b_)[:2]; o['air' + s] = r['an' + s][2] - h_
        o['kth' + s] = swing(r['hi' + s], r['an' + s], unit(ft * .7 - P[:, 1]), r['kp' + s])
    return o

def push(b, d):
    o = {}; Rp = rz(b['yaw'] + math.pi / 2) @ b['Rp'] @ rv(d['pt']); P = b['pel'] + d['pel']
    o['Rpel'], o['pel'] = Rp, P; R = Rp; q = P; prev = 0; o['Rsp'] = []; o['Jsp'] = []
    for j, z in enumerate(J):
        q = q + R[..., 2] * (z - prev); prev = z
        R = R @ b[f'S{j}'] @ rv(d[f's{j}']); o['Rsp'].append(R); o['Jsp'].append(q)
    C = lambda v: q + mv(R, (v - Z * J[2]).expand(q.shape))
    o['Rch'] = R; o['neck'] = C(V(0, 0, NECK)); H = b['Rhead'] @ rv(d['hd']); o['Rhead'] = H
    o['headj'] = o['neck'] + unit(R[..., 2] + H[..., 2]) * (HEADJ - NECK)
    o['head'] = o['headj'] + H[..., 2] * (HEADC - HEADJ)
    N = rv(d['sr']); Rs = N @ b['Rs']; c = b['cross'] + d['sw']
    o['Rs'], o['cross'], o['tip'], o['pommel'] = Rs, c, c + Rs[..., 2] * M_BLADE, c - Rs[..., 2] * M_POMMEL
    o['lf'] = b['lf'] + d['lf']
    for j, (s, sg) in enumerate((('R', -1), ('L', 1))):
        m = V(sg, 1, 1); Rc = R @ b['Rcl' + s] @ rv(-sg * d['cl' + s][..., :1] * Y) @ rz(-sg * d['cl' + s][..., 1])
        k = C(T_(CLAV) * m); S = k + mv(Rc, (T_(SHO - CLAV) * m).expand(k.shape))
        o['Rcl' + s], o['cl' + s], o['sh' + s] = Rc, k, S
        ref = mv(R, b['ref' + s] if 'ref' + s in b else V(sg * .5, .45, -.75).expand(S.shape))
        if s == 'R':
            E = rz(d['roll'][..., 0]); h = b['haR']
            tl = rv(torch.cat([d['tiltR'], 0 * d['tiltR'][..., :1]], -1))
            W = h + mv(tl @ E, b['offR'] - h)
            o['RhR'] = Rs @ tl @ E @ b['GR']; o['wrR'] = c + mv(Rs, W); o['haR'] = c + mv(Rs, h)
            o['elR'], o['enR'], o['ovR'] = limb(S, o['wrR'], UARM, FARM, ref, b['ethR'] + d['eth'][..., 0])
        else:
            W = o['neck'] + mv(R, b['offL'] + d['wrL'])
            o['wrL'] = W
            o['elL'], o['enL'], o['ovL'] = limb(S, W, UARM, FARM, ref, b['ethL'] + d['eth'][..., 1])
            o['RhL'] = free_hand(S, o['elL'], W, o['enL'], sg, b['hLa'] + d['hLa'])
            o['haL'] = W + o['RhL'][..., 1] * 0.08
        y = b['fy' + s] + d['fy'][..., j]; ft = torch.stack([y.cos(), y.sin(), 0 * y], -1)
        l, hh = heights(ft, o['lf'][..., j])
        A = torch.cat([b['ball' + s] + d['foot'][..., 2 * j:2 * j + 2] - l[..., :2], (hh + b['air' + s] + d['air'][..., j])[..., None]], -1)
        o['an' + s], o['ft' + s] = A, ft; o['to' + s] = A + l + ft * (.15 - TOE_Y) - Z * (.05 + TOE_Z); o['ball' + s] = A + l
        o['hi' + s] = P + Rp[..., 0] * sg * HIP_X
        o['kn' + s], o['kp' + s], o['kov' + s] = limb(o['hi' + s], A, THIGH, SHIN, unit(ft * .7 - Rp[..., 1]), b['kth' + s] + d['kth'][..., j])
    return o

def poses(q, like):
    n = len(q['pel']); N = {k: q[k].detach().numpy().astype(float) for k in TENSORS}; o = []
    for t in range(n):
        x = {k: v[t].tolist() for k, v in N.items()}
        x['Rsp'] = [y[t].detach().tolist() for y in q['Rsp']]
        x['Jsp'] = [y[t].detach().tolist() for y in q['Jsp']]
        x.update(ovR=0., ovL=0., kovR=0., kovL=0., tau=like['tau'], phi=like['phi'], hR='handshake', hL='free')
        o.append(x)
    return o

# ---- anatomical & collision constraints
RT = dict(thigh=torch.tensor([.080, .081, .079, .076, .070, .062, .054]),
          shin=torch.tensor([.058, .062, .060, .052, .046, .042]),
          foot=torch.full((4,), .068), arm=torch.full((4,), .047),
          fore=torch.linspace(.047, .037, 6), hand=torch.full((3,), .052),
          blade=torch.full((24,), .010), guard=torch.full((5,), .012))

def parts(q):
    o = {}
    for s in 'RL':
        o['thigh' + s] = seg(q['hi' + s], q['kn' + s], 7, .1, 1.)
        o['shin' + s] = seg(q['kn' + s], q['an' + s], 6)
        o['foot' + s] = seg(q['an' + s] - q['ft' + s] * .02 - Z * .03, q['to' + s] - q['ft' + s] * .02 + Z * .02, 4)
        o['arm' + s] = seg(q['sh' + s], q['el' + s], 4, .45, 1.)
        o['fore' + s] = seg(q['el' + s], q['wr' + s], 6)
        o['hand' + s] = seg(q['wr' + s], q['wr' + s] + q['Rh' + s][..., 1] * .08, 3) + (q['Rh' + s] @ T_([.008, 0, -.015]))[:, None]
    o['blade'] = seg(q['pommel'], q['tip'], 24)
    e = q['Rs'][..., 0] * M_CROSS
    o['guard'] = seg(q['cross'] - e, q['cross'] + e, 5)
    return o

TIGHT = ('knee', 'toes', 'spine', 'elbow', 'lean', 'shoulder_back', 'shoulder_across', 'shoulder_turn')
LIM = {k: ((a + (b - a) * .04 if k not in TIGHT else a), b - (b - a) * (.04 if k != 'elbow' else 0)) for k, (a, b) in LIMIT.items()}

def possible(q, add, quick=False, arm=''):
    a = angles(q); T = len(q['pel'])
    for k, x in a.items():
        b = k.split('.')[0]
        if arm and k[-2:] != '.' + arm: continue
        if b in LIM:
            lo, hi = LIM[b]; w = .4 if 'shoulder' in b and 'turn' not in b else 2.
            e = torch.nan_to_num((pos(x - hi) + pos(lo - x)) / w, nan=0.); add('limit', e ** 2 + e)
        if b in SPEED and T > 1:
            y = x[1:] - x[:-1]; y = torch.nan_to_num(torch.remainder(y + 180, 360) - 180, nan=0.)
            e = pos(y.abs() - .72 * SPEED[b]) / 2; add('speed', e ** 2 + e)
            add('smooth', 2 * ((1 + ((y[1:] - y[:-1]) / 3.) ** 2).sqrt() - 1), .4)
    P = parts(q); mid = lambda x, w: x[:-1] * (1 - w) + x[1:] * w
    add('floor', (pos(.025 - P['blade'][..., 2]) / .006) ** 2)
    for w in ((0., .5) if T > 1 and not quick else (0.,)):
        h = P if w == 0 else {k: mid(v, w) for k, v in P.items()}
        for x in (() if quick else ('thigh', 'shin', 'foot')):
            for y in ('thigh', 'shin', 'foot'):
                v = gap(h[x + 'R'], h[y + 'L'], RT[x], RT[y]); add('through', (v / .006) ** 2 + v / .006)
        for x, y in () if quick else (('foreR', 'foreL'), ('foreR', 'handL'), ('foreL', 'handR'), ('armR', 'foreL'), ('armL', 'foreR'), ('armR', 'handL'), ('armL', 'handR')):
            v = gap(h[x], h[y], RT[x[:-1]], RT[y[:-1]]); add('through', (v / .006) ** 2 + v / .006)
        for s in arm or 'RL':
            for x in ('fore', 'hand', 'arm'):
                for l in 'RL':
                    v = gap(h[x + s], h['thigh' + l], RT[x], RT['thigh']); add('through', (v / .006) ** 2)
            for y in ('thigh', 'shin', 'foot'):
                for x in ('blade', 'guard'):
                    v = gap(h[x], h[y + s], RT[x], RT[y] + .004); add('through', (v / .006) ** 2 + v / .006)
        for x in [a_ + s_ for a_ in ('fore', 'arm') for s_ in arm or 'RL']:
            v = gap(h['blade'][:, 9:], h[x], RT['blade'][9:], RT[x[:-1]]); add('through', (v / .006) ** 2 + v / .006)
        if not arm or arm == 'L':
            v = gap(h['blade'], h['handL'], RT['blade'], RT['hand']); add('through', (v / .006) ** 2 + v / .006)
    for b_, R_, p_ in (('chest', q['Rch'], q['Jsp'][2]), ('ribs', q['Rsp'][1], q['Jsp'][1]), ('waist', q['Rsp'][0], q['Jsp'][0]),
                       ('pelvis', q['Rpel'], q['pel']), ('head', q['Rhead'], q['headj']), ('neck', q['Rch'], q['neck'])):
        v = pos(.016 - inside(torch.cat([P['blade'], P['guard']], 1), b_, R_, p_)); add('through', (v / .006) ** 2 + v / .006)
        for s in arm or 'RL':
            for x in ('fore', 'hand') + (('arm',) if b_ in ('head', 'neck') else ()):
                v = pos(RT[x] - .002 - inside(P[x + s], b_, R_, p_)); add('through', (v / .006) ** 2 + v / .006)
    for s in arm or 'RL':
        add('reach', (pos((q['wr' + s] - q['sh' + s]).norm(dim=-1) - .982 * (UARM + FARM)) / .004) ** 2)
        add('reach', (q['kov' + s] / .003) ** 2 + (pos((q['an' + s] - q['hi' + s]).norm(dim=-1) - .992 * (THIGH + SHIN)) / .004) ** 2)
    lat = q['Rpel'][..., 0].detach()
    add('sides', (pos(.12 - dot(q['knL'] - q['knR'], lat)) / .03) ** 2)
    add('sides', (pos(.02 - dot(q['anL'] - q['anR'], lat)) / .04) ** 2, .6)
    return a

LR = dict(pel=.004, pt=.008, s0=.006, s1=.006, s2=.006, hd=.006, clR=.006, clL=.006, sw=.005, sr=.012,
          roll=.012, tiltR=.005, wrL=.005, hLa=.008, eth=.02, kth=.012, foot=.005, fy=.012, lf=.008, air=.004)

def even(T, w=1.6):
    i = torch.arange(T)[:, None]
    K = sum(torch.exp(-((i - j) / w) ** 2 / 2) for j in (i.T, -i.T, 2 * (T - 1) - i.T))
    return K / K.sum(1, True)

def descend(b, cost, T, iters, d0=None, mask=1.):
    d = {k: (d0[k].clone() if d0 else torch.zeros(T, n)).requires_grad_(True) for k, n in VEC.items()}
    opt = torch.optim.Adam([dict(params=[v], lr=LR[k], base=LR[k]) for k, v in d.items()])
    S = even(T) if T > 8 else torch.eye(T)
    hold = lambda: {k: (S @ v) * mask for k, v in d.items()}
    for it in range(iters):
        f = it / iters; firm = 1 + 5 * max(0, f - .5) * 2
        for g in opt.param_groups: g['lr'] = g['base'] * min(1, (it + 1) / 25) * (.5 + .5 * math.cos(math.pi * f)) + 1e-5
        opt.zero_grad(); E = {}
        cost(push(b, hold()), hold(), lambda k, v, w=1.: E.__setitem__(k, E.get(k, 0) + (v * w).sum()))
        l = sum(v * (firm if k in ('through', 'limit', 'speed') else 1) for k, v in E.items())
        l.backward()
        for v in d.values():
            v.grad = torch.nan_to_num(v.grad) if v.grad is not None else torch.zeros_like(v)
            torch.nn.utils.clip_grad_norm_([v], 1e4)
        opt.step()
    with torch.no_grad():
        h = hold(); E = {}; q = push(b, h)
        cost(q, h, lambda k, v, w=1.: E.__setitem__(k, E.get(k, 0) + float((v * w).sum())))
    return q, h, E

rho = lambda x: 2 * ((1 + x * x).sqrt() - 1)

def ease(n):
    """Solve guard station n with 0 human.py faults, <2.5 cm balance sway, comfortable arm/wrist, and free left hand behind back."""
    p = seed(n)
    b = {k: T_(v)[None] if not torch.is_tensor(v) else v[None] for k, v in pull(p).items()}
    r = {k: T_(p[k])[None] for k in TENSORS}
    starts = ((0, 0), (35, 0), (-35, 0), (80, 0), (-80, 0))
    def cost(q, d, add):
        a = possible(q, add)
        add('sword', (d['sw'] / .03) ** 2); add('sword', (d['sr'] / rad(6)) ** 2)
        for k, w in (('head', .02), ('pel', .025), ('neck', .025), ('knR', .03), ('knL', .03)):
            add('like', rho((q[k] - r[k]) / w))
        for k, w in (('foot', .02), ('fy', rad(8)), ('lf', rad(6)), ('air', .003), ('roll', rad(30)), ('tiltR', rad(18)),
                     ('wrL', .025), ('hLa', rad(12)), ('clR', rad(8)), ('clL', rad(8)), ('pt', rad(8)),
                     ('s0', rad(8)), ('s1', rad(8)), ('s2', rad(8)), ('hd', rad(8)), ('kth', rad(14)), ('eth', rad(45))):
            add('like', (d[k] / w) ** 2, .4)
        for s in 'RL':
            add('ease', (pos(14 - a['elbow.' + s]) / 4) ** 2)
            add('ease', .6 * (pos(torch.nan_to_num(a['forearm_turn.' + s], nan=0.).abs() - 55) / 12) ** 2)
            add('ease', .6 * (pos(a['wrist_bend.' + s].abs() - 35) / 10) ** 2)
            add('ease', .6 * (pos(a['wrist_side.' + s] - 24) / 8) ** 2 + .6 * (pos(-14 - a['wrist_side.' + s]) / 8) ** 2)
            add('ease', .5 * (a['shoulder_turn.' + s] / 6) ** 2)
        add('balance', (pos(sway(q) - .02) / .015) ** 2)
    best = None; ways = []
    for e0, e1 in starts:
        d0 = {k: torch.zeros(1, m) for k, m in VEC.items()}
        d0['eth'][0] = T_([rad(e0), rad(e1)])
        x = descend(b, cost, 1, 400, d0)
        ways.append((e0, e1, round(sum(x[2].values()), 1)))
        best = min((x, best) if best else (x,), key=lambda y: sum(y[2].values()))
    q, d, E = best; o = poses(q, p)[0]
    f = test(dict(name=n, trim=[0, 8], fps=30, men=[[o] * 9]), deep=6, slack=.5)[0]
    jt = {k: round(float(v[0]), 1) for k, v in joints([o] * 2).items()
          if k[-2:] in ('.R', '.L') and k.split('.')[0] in ('elbow', 'forearm_turn', 'shoulder_turn', 'wrist_bend', 'wrist_side')}
    return n, o, f, round(float(sway(q)[0]) * 100, 1), ways, jt

# ---- Lecküchner Messer strikes, lines, edges, and offline footwork
STRIKES = {
    # Zornhau (descending diagonal long-edge cut with passing step)
    ('Luginsland', 'SchrankhutL'): ('cut', 'Zornhau', 1, 'LangerOrt', 0.0),
    ('Luginsland', 'EberL'): ('cut', 'Zornhau', 1, 'LangerOrt', 0.0),
    # Geférhau (endangering cut from Luginsland dropping point low, gathering/lunge step)
    ('Luginsland', 'EberR'): ('cut', 'Geférhau', 1, 'LangerOrt', 0.0),
    ('Luginsland', 'SchrankhutR'): ('cut', 'Geférhau', 1, 'LangerOrt', 0.0),
    ('Luginsland', 'Bastei'): ('cut', 'Geférhau', 1, 'LangerOrt', 0.0),
    # Oberhau (descending long-edge cut)
    ('Luginsland', 'LangerOrt'): ('cut', 'Oberhau', 1, None, 0.0),
    ('StierR', 'Bastei'): ('cut', 'Oberhau', 1, 'LangerOrt', 0.0),
    ('StierR', 'SchrankhutL'): ('cut', 'Oberhau', 1, 'LangerOrt', 0.0),
    ('StierL', 'SchrankhutR'): ('cut', 'Oberhau', 1, 'LangerOrt', 0.0),
    ('StierL', 'Bastei'): ('cut', 'Oberhau', 1, 'LangerOrt', 0.0),
    # Unterhau (rising cut from below to watchtower)
    ('Bastei', 'Luginsland'): ('rise', 'Unterhau', -1, 'LangerOrt', 0.0),
    ('SchrankhutR', 'Luginsland'): ('rise', 'Unterhau', 1, 'LangerOrt', 0.0),
    ('SchrankhutL', 'Luginsland'): ('rise', 'Unterhau', 1, 'LangerOrt', 0.0),
    ('EberR', 'Luginsland'): ('rise', 'Unterhau', 1, 'LangerOrt', 0.0),
    ('EberL', 'Luginsland'): ('rise', 'Unterhau', 1, 'LangerOrt', 0.0),
    # Wecker (rousing cross-cut with offline leap right, -Y)
    ('SchrankhutR', 'StierL'): ('rise', 'Wecker', 1, None, -0.22),
    ('EberR', 'StierL'): ('rise', 'Wecker', 1, None, -0.22),
    ('Luginsland', 'StierL'): ('cut', 'Wecker', 1, None, -0.22),
    # Entrüsthau (disarming/scaffolding cut with offline leap left, +Y, short/blunt edge)
    ('SchrankhutL', 'StierR'): ('rise', 'Entrüsthau', -1, None, 0.22),
    ('Bastei', 'StierR'): ('rise', 'Entrüsthau', -1, None, 0.22),
    ('EberL', 'StierR'): ('rise', 'Entrüsthau', -1, None, 0.22),
    # Zwinger (constraining short-edge cut over blade)
    ('Bastei', 'StierL'): ('rise', 'Zwinger', -1, None, 0.0),
    ('SchrankhutL', 'LangerOrt'): ('rise', 'Zwinger', -1, None, 0.0),
    # Wincker (waver: long edge winding to opposite opening)
    ('StierR', 'StierL'): ('cut', 'Wincker', 1, None, 0.0),
    ('StierL', 'StierR'): ('cut', 'Wincker', 1, None, 0.0),
    ('StierR', 'EberL'): ('cut', 'Wincker', 1, None, 0.0),
    ('StierL', 'EberR'): ('cut', 'Wincker', 1, None, 0.0),
}

def info(a, b):
    if (a, b) in STRIKES: return STRIKES[(a, b)]
    if b == 'LangerOrt': return ('thrust', 'Stich (Langer Ort)', 1, None, 0.0)
    return ('change', 'Wechsel / Winden', 1, None, 0.0)

def kind(a, b): return info(a, b)[0]
def lead(p): return 'R' if p['anR'][0] > p['anL'][0] else 'L'
def ramp(t, a, b): x = ((t - a) / (b - a)).clamp(0, 1); return x ** 3 * (10 - 15 * x + 6 * x * x)
def slerp(A, B, s): w = T_(Ro.from_matrix((A.T @ B).numpy().astype(float)).as_rotvec()); return A @ rv(w * s[:, None])
def carry(a, b, v): k = np.cross(a, b); c = a @ b; v = v + np.cross(k, v) + np.cross(k, np.cross(k, v)) / max(1 + c, 1e-3); v = v - b * (v @ b); return v / np.linalg.norm(v)
nrm = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True)
PASS = [(), ((.2, 0, 1),), ((.35, -.9, .1),), ((.35, .9, .1),), ((.85, 0, -.45),), ((-.55, .45, .7),), ((-.6, -.5, .6),)]
WAYS = [(w, r, o) for o in (0., .12) for w in range(2 * len(PASS)) for r in (0, 1)]

def blade(ks, tn, spin):
    tk = np.array([k[0] for k in ks]); d = nrm(np.array([k[2][:, 2] if len(np.shape(k[2])) == 2 else k[2] for k in ks], float))
    T = tk[-1]; fine = np.linspace(0, T, 241); S = []
    for x in fine:
        k = min(int(np.searchsorted(tk, x, 'right')) - 1, len(tk) - 2); f = (x - tk[k]) / (tk[k + 1] - tk[k])
        g = f if len(tk) > 2 else f ** 3 * (10 - 15 * f + 6 * f * f); an = math.acos(np.clip(d[k] @ d[k + 1], -1, 1))
        S.append((math.sin((1 - g) * an) * d[k] + math.sin(g * an) * d[k + 1]) / math.sin(an) if an > .02 else d[k] + (d[k + 1] - d[k]) * g)
    S = nrm(np.array(S))
    if len(tk) > 2:
        w = 14; k = np.exp(-.5 * (np.arange(-2 * w, 2 * w + 1) / w) ** 2); k /= k.sum()
        q = np.stack([np.convolve(np.pad(S[:, c], 2 * w, mode='edge'), k, 'valid') for c in range(3)], -1)
        e = np.clip(np.minimum(fine, T - fine) / .22, 0, 1); e = (e * e * (3 - 2 * e))[:, None]; S = nrm(S * (1 - e) + nrm(q) * e)
    x = [np.array(ks[0][2], float)[:, 0]]
    for i in range(1, len(S)): x.append(carry(S[i - 1], S[i], x[-1]))
    x = np.array(x); y = np.cross(S, x); full = [(k[0], np.array(k[2], float)[:, 0]) for k in ks if len(np.shape(k[2])) == 2]; an = []
    for tt, e in full: i = np.abs(fine - tt).argmin(); an.append(math.atan2(e @ y[i], e @ x[i]))
    an = np.unwrap(an)
    if spin: an[1:] -= 2 * math.pi * np.sign(an[1] - an[0] or 1)
    tt = np.array([f[0] for f in full])
    a = PchipInterpolator(tt, an)(fine) if len(tt) > 2 else an[0] + (an[-1] - an[0]) * (lambda f: f ** 3 * (10 - 15 * f + 6 * f * f))(fine / T)
    X_ = x * np.cos(a)[:, None] + y * np.sin(a)[:, None]
    g = np.array([np.interp(tn, fine, c) for c in np.concatenate([S, X_], 1).T]).T
    z = nrm(g[:, :3]); e = nrm(g[:, 3:] - z * (g[:, 3:] * z).sum(1, keepdims=True))
    return T_(np.stack([e, np.cross(z, e), z], -1)), float(np.abs(np.diff(an)).sum())

def soft(t, T, w=.26):
    h = lambda s: 2 * s ** 2 - s ** 3
    return np.where(t < w, w * h(np.clip(t / w, 0, 1)), np.where(t > T - w, T - w * h(np.clip((T - t) / w, 0, 1)), t))

def floor_point(q):
    held = lambda x: torch.cat([x[:1]] * 2 + [x] + [x[-1:]] * 2)
    W = [(w, (q[a] + q[b]) / 2) for a, b, w in PARTS]; k = sum(w for w, _ in W)
    W = [(w / k * 80, x) for w, x in W] + [(M_MASS, q['cross'] + q['Rs'][..., 2] * M_COM)]
    top = bot = 0
    for w, x in W:
        y = held(x); a = ((y[2:] - 2 * y[1:-1] + y[:-2]) * FPS ** 2)[1:-1]; g = (9.81 + a[:, 2:])
        top = top + w * (g * x[:, :2] - a[:, :2] * x[:, 2:]); bot = bot + w * g
    return top / bot

CORNER = [(i, j) for i in range(8) for j in range(i)]
def standing(q, air):
    P = []; on = []
    for j, s in enumerate('RL'):
        f = q['ft' + s]; e = torch.stack([-f[..., 1], f[..., 0]], -1) * .03
        heel = (q['an' + s] - f * .045)[..., :2]; ball = q['ball' + s][..., :2]; toe = (q['ball' + s] + f * .05)[..., :2]
        d = air[j] < .008; flat = d & (q['lf'][..., j] < rad(9)); h = torch.where(flat[:, None], heel, ball)
        P += [toe + e, toe - e, h + e, h - e]; on += [d] * 4
    P = torch.stack(P, 1); on = torch.stack(on, 1); first = on.float().argmax(1)
    P = torch.where(on[..., None], P, P[torch.arange(len(P)), first][:, None])
    return P.detach(), on.any(1)

def under(P, x):
    a, b = P[:, [c[0] for c in CORNER]], P[:, [c[1] for c in CORNER]]; e = b - a; L = (e * e).sum(-1)
    n = torch.stack([-e[..., 1], e[..., 0]], -1); sd = (n[:, :, None] * (P[:, None] - a[:, :, None])).sum(-1)
    sx = (n * (x[:, None] - a)).sum(-1)
    out = ((L > 1e-7) & (((sd.amin(-1) > -1e-6) & (sx < 0)) | ((sd.amax(-1) < 1e-6) & (sx > 0)))).any(1)
    k = (((x[:, None] - a) * e).sum(-1) / L.clamp(1e-7)).clamp(0, 1); y = a + e * k[..., None]
    i = ((y - x[:, None]) ** 2).sum(-1).argmin(1)
    return torch.where(out[:, None], y[torch.arange(len(x)), i], x)

def carried(q, air):
    with torch.no_grad():
        P, on = standing(q, air); z = floor_point(q)
        h = sum(w * (q[a] + q[b])[..., 2] / 2 for a, b, w in PARTS) / sum(w for *_, w in PARTS); n = len(z)
        up = torch.zeros(n, n); i = torch.arange(n); up[i, i] = -2.; up[i[1:], i[1:] - 1] = 1.; up[i[:-1], i[:-1] + 1] = 1.; up *= FPS ** 2
        J3 = torch.diff(torch.cat([torch.zeros(2, n), torch.eye(n), torch.zeros(2, n)]), n=3, dim=0)
        M = torch.eye(n) - h[:, None] / 9.81 * up; w = on.float() * 3; pin = torch.zeros(n); pin[[0, 1, -2, -1]] = 1e4
        K = torch.linalg.solve(torch.eye(n) * .004 + torch.diag(pin) + J3.T @ J3 * 60 + (M.T * w) @ M, (M.T * w))
        d = torch.zeros(n, 2)
        for _ in range(250): d = K @ (under(P, z + M @ d) - z)
        left = (under(P, z + M @ d) - z - M @ d).norm(dim=-1) * on
        return d, left

def plan(a, b, A, B, back=False, way=0, spin=0, out=0., plain=False, slow=1.):
    k0, title, edge_sg, through, dy = info(a, b)
    k = 'change' if plain else k0
    if plain: dy = 0.0; through = None
    la, lb = lead(A), lead(B); PA, PB = pull(A), pull(B); step = la != lb
    st_kind = 'offline' if abs(dy) > 0.05 and not back else ('back' if back else 'pass') if step else ('gather' if k != 'change' else 'none')
    m = dict(kind=k, name=title, edge_want=edge_sg, **{'from': a, 'to': b}, through=through, step=st_kind, lead=[la, lb])
    far = float(torch.arccos((PA['Rs'][:, 2] * PB['Rs'][:, 2]).sum().clamp(-1, 1)))
    stay = (la if not back else 'RL'[la == 'R']) if step else 'RL'[la == 'R']
    go = 'RL'[stay == 'R']
    adv = V(.26 if st_kind == 'gather' else (.20 if st_kind == 'offline' and not step else 0.), dy)
    shift = PA['ball' + stay] - PB['ball' + stay] + adv
    mv2 = torch.cat([shift, V(0.)]); keys = []; end = PB['pel'] + mv2
    if k in ('cut', 'rise'):
        T, hit = (1.00, .82) if b == 'LangerOrt' else (1.20, .74) if k == 'cut' else (1.28, .74)
        m['hit'] = hit; foot = (hit - .58, hit + .02); m['sweep'] = [hit - .36, T - .12]; body = (0., max(hit + .10, T - .16))
        if b != 'LangerOrt' and through == 'LangerOrt':
            side = -.30 if b.endswith('R') else .30 if b.endswith('L') else 0.
            if k == 'cut':
                keys.append((hit, [.56, .10 * side, -.04], turned((.94, -.08 * side, .22), (.22, side, -.88)).numpy()))
            else:
                e = edge_sg
                keys.append((hit, [.54, .10 * side, -.06], turned((.94, .05 * side, .18), (e * .22, -e * side, e * .88)).numpy()))
    elif k == 'thrust':
        T = .95; body = (0., .90); foot = (.22, .84); m['line'] = .42
        if PA['Rs'][0, 2] < .6:
            T = 1.15; body = (0., 1.10); foot = (.42, 1.04); m['line'] = .54
            keys.append((.52, [.38, -.06, -.28], turned((.96, .02, .18), (.18, -.20, -.95)).numpy()))
        m['hit'] = foot[1]
    else:
        T = (.90 if step else .72) + .18 * max(0, far - 1.4); foot = (.14, T - .14); body = (0., T - .05)
    walk = float((PB['ball' + go] + shift - PA['ball' + go]).norm()); air = .20 + .30 * walk; end_ = foot[1]
    tail = .24 if b == 'LangerOrt' and k != 'change' else .12 if step or st_kind in ('gather', 'offline') else 0.
    if k == 'change':
        c = (foot[0] + foot[1]) / 2; T = max(T, air + (.54 if walk > .5 else .38)); c = T / 2 if walk > .03 else c
        foot = (c - air / 2, c + air / 2) if walk > .03 else foot; body = (0., T - .05); tail = 0.
    else:
        foot = (end_ - air, end_); late = max(0., .28 - foot[0]); T += late + tail
        foot = tuple(x + late for x in foot); body = (0., T - .05); keys = [(x + late, c, r_) for x, c, r_ in keys]
        m.update({x: m[x] + late for x in ('hit', 'line') if x in m})
        m.update({'sweep': [x + late for x in m['sweep']]} if 'sweep' in m else {})
    T *= slow; foot = tuple(x * slow for x in foot); body = tuple(x * slow for x in body); tail *= slow
    keys = [(x * slow, c, r_) for x, c, r_ in keys]
    m.update({x: m[x] * slow for x in ('hit', 'line') if x in m})
    m.update({'sweep': [x * slow for x in m['sweep']]} if 'sweep' in m else {}); m['slow'] = slow
    n = round(T * FPS) + 1; t = torch.arange(n) / FPS; T = (n - 1) / FPS; tn = t.numpy().astype(float)
    Ts = round((T - round(tail * FPS) / FPS * .8) * FPS) / FPS; tn = np.minimum(tn, Ts)
    m.update(T=T, n=n, foot=list(foot), stay=stay, go=go, shift=shift.tolist())
    s = ramp(t, *body); early = ramp(t, body[0], body[1] - .08)
    lin = lambda x, y, w: x + (y - x) * w[:, None] if x.dim() else x + (y - x) * w
    o = {}; o['yaw'] = lin(T_(PA['yaw']), T_(PB['yaw']), s)
    for x in ('Rp', 'S0', 'S1', 'S2', 'RclR', 'RclL', 'GR'):
        o[x] = slerp(PA[x], PB[x], early if x[0] == 'S' else s)
    o['Rhead'] = slerp(PA['Rhead'], PB['Rhead'], s); o['pel'] = lin(PA['pel'], end, s)
    if step:
        x = ((t - max(0, foot[0] - .28)) / (min(T, foot[1] + .24) - max(0, foot[0] - .28))).clamp(0, 1)
        o['pel'] = o['pel'] + Z * (.5 * (1 - torch.cos(2 * math.pi * x)) * max(0, .78 - float(PA['pel'][2] + end[2]) / 2) * .7)[:, None]
    R = rz(o['yaw'] + math.pi / 2) @ o['Rp']; mid = o['pel']; prev = 0
    for j, z in enumerate(J): mid = mid + R[..., 2] * (z - prev); prev = z; R = R @ o[f'S{j}']
    mid = (mid + R[..., 2] * (SHO[2] - J[2])).numpy().astype(float); f = -R[..., 1].numpy().astype(float)
    turn_ = np.unwrap(np.arctan2(f[:, 1], f[:, 0])) * (1 if way < len(PASS) else 0)
    Q = np.stack([np.stack([np.cos(turn_), -np.sin(turn_), 0 * turn_], -1),
                  np.stack([np.sin(turn_), np.cos(turn_), 0 * turn_], -1),
                  np.stack([0 * turn_, 0 * turn_, 0 * turn_ + 1], -1)], 1)
    ks = [(0., PA['cross'].numpy() - mid[0], PA['Rs'].numpy()), *[(x, np.array(c), r) for x, c, r in keys], (Ts, (PB['cross'] + mv2).numpy() - mid[-1], PB['Rs'].numpy())]
    for z in PASS[way % len(PASS)]:
        ks.append(((m['sweep'][0] + .08 if k in ('cut', 'rise') else Ts * .45 if not keys else keys[0][0] * .5), None, np.array(z)))
    ks = [(x, None if c is None else np.asarray(c, float) @ Q[int(round(x * FPS))], Q[int(round(x * FPS))].T @ np.asarray(r_, float)) for x, c, r_ in sorted(ks, key=lambda x: x[0])]
    Rs_, turn = blade(ks, soft(tn, Ts) if len(ks) > 2 else tn, spin); o['Rs'] = T_(Q) @ Rs_; m['turn'] = turn
    ks = [x for x in ks if x[1] is not None]; tk = np.array([x[0] for x in ks]); w = ramp(t, 0, Ts)
    rel = np.array([x[1] for x in ks]); ln = np.linalg.norm(rel, axis=1); dr = rel / ln[:, None]
    if len(ks) == 2:
        g = w.numpy().astype(float); an = math.acos(np.clip(dr[0] @ dr[1], -1, 1))
        u = (np.sin((1 - g) * an)[:, None] * dr[0] + np.sin(g * an)[:, None] * dr[1]) / max(math.sin(an), 1e-6) if an > .02 else dr[0] + (dr[1] - dr[0]) * g[:, None]
        l = ln[0] + (ln[1] - ln[0]) * g
    else:
        u = nrm(PchipInterpolator(tk, dr)(soft(tn, Ts))); l = PchipInterpolator(tk, ln)(soft(tn, Ts))
    u = np.einsum('tij,tj->ti', Q, u); x = np.clip(tn / Ts, 0, 1)
    o['cross'] = T_(mid + u * np.minimum(l + out * (16 * (x * (1 - x)) ** 2), np.maximum(l, .64))[:, None])
    o['offR'] = lin(PA['offR'], PB['offR'], s); o['haR'] = lin(PA['haR'], PB['haR'], s)
    o['offL'] = lin(PA['offL'], PB['offL'], s); o['hLa'] = lin(PA['hLa'], PB['hLa'], s)
    for j, x in enumerate('RL'):
        o['kth' + x] = PA['kth' + x] + wrap(float(PB['kth' + x] - PA['kth' + x])) * s; o['eth' + x] = 0 * t
        second = st_kind in ('gather', 'offline') and not step
        u = ramp(t, *foot) if x == go else ramp(t, foot[0] + .20, foot[1] + .16) if second else ramp(t, foot[0] - .05, foot[1])
        e = PB['ball' + x] + shift; o['fy' + x] = lin(PA['fy' + x], PB['fy' + x], u); o['ball' + x] = lin(PA['ball' + x], e, u)
        far_ = float((e - PA['ball' + x]).norm())
        v0, v1 = [f + c for f, c in zip(foot if x == go or not second else (foot[0] + .20, foot[1] + .16), (-.05, .05))]
        arc = ramp(t, v0, v0 + .20) * (1 - ramp(t, v1 - .20, v1))
        o['air' + x] = lin(PA['air' + x], PB['air' + x], u) + arc * (min(.055, .2 * far_) if far_ > .03 else 0)
        o.setdefault('_lf', []).append(lin(PA['lf'][j], PB['lf'][j], u) + torch.sin(math.pi * u) * (1 - u) * rad(32) * min(1, far_ / .6))
    o['lf'] = torch.stack(o.pop('_lf'), -1)
    still = {x: torch.zeros(n, y) for x, y in VEC.items()}; q = push(o, still); air = [o['airR'], o['airL']]
    go_, left = carried(q, air); go_ = torch.cat([go_, 0 * go_[:, :1]], -1)
    o['pel'] = o['pel'] + go_; o['cross'] = o['cross'] + go_
    m['weight'] = [round(float(go_.norm(dim=-1).max()), 3), round(float(left.max()), 3)]
    q = push(o, still)
    for x in 'RL':
        loc = lambda v: (v[..., None, :] @ q['Rch'])[..., 0, :]
        u = loc(unit(q['wr' + x] - q['sh' + x])).double()
        def ends(P):
            C, S_ = T_(P['Rch']), T_(P['sh' + x]); v = unit(T_(P['wr' + x]) - S_); h = unit(T_(P['el' + x]) - S_)
            h = h - v * (h * v).sum(); return unit((unit(h) if h.norm() > .02 else T_(P['en' + x])) @ C).double()
        N = [ends(A)]
        for i in range(1, n):
            k_ = torch.linalg.cross(u[i - 1], u[i]); c = (u[i - 1] * u[i]).sum(); v = N[-1]
            v = v + torch.linalg.cross(k_, v) + torch.linalg.cross(k_, torch.linalg.cross(k_, v)) / (1 + c)
            v = v - u[i] * (v * u[i]).sum(); N.append(v / v.norm())
        z = ends(B); d = math.atan2(float((z * torch.linalg.cross(u[-1], N[-1])).sum()), float((z * N[-1]).sum()))
        o['ref' + x] = torch.stack(N).float(); o['eth' + x] = d * s
    return m, o, t

def pace(a, b, A, B, back, plain):
    L = []
    for slow in (1., 1.08, 1.16, 1.25, 1.35, 1.5):
        w = plan(a, b, A, B, back, plain=plain, slow=slow)[0]['weight'][1]; L.append((w, slow))
        if w < .03: return slow
    return min(L)[1]

def search(base, n, ROLL=(-75, -50, -25, 0, 25, 50, 75)):
    """Dynamic program for weapon grip roll + right elbow swing along the planned path."""
    zero = lambda: {x: torch.zeros(n, y) for x, y in VEC.items()}; Rs = base['Rs']
    K = np.arange(-180, 180, 20, float); C = {}; E = {}; H = {}
    with torch.no_grad():
        for q_, r0 in enumerate(ROLL):
            c_ = np.zeros((len(K), n)); e_ = np.zeros((len(K), n, 3)); h_ = np.zeros((len(K), n))
            d = zero(); d['sr'] = Rs[..., 2] * rad(r0)
            for i, e in enumerate(K):
                d['eth'][:, 0] = rad(e); q = push(base, d); c = torch.zeros(n)
                def add(k_, v, w=1.):
                    if k_ in ('limit', 'through', 'reach') and len(v) == n: c.add_(v.reshape(n, -1).sum(1).clamp(0, 400) * w)
                a = possible(q, add, quick=True, arm='R')
                c_[i] = c.numpy() + (e / 70) ** 2; e_[i] = q['elR'].numpy(); h_[i] = torch.nan_to_num(a['forearm_turn.R']).numpy()
            C[q_], E[q_], H[q_] = c_, e_, h_
        def way(c, step):
            o = c[:, 0]; L = []
            for t in range(1, n):
                x = o[:, None] + step(t); b = x.argmin(0); L.append(b); o = x[b, np.arange(len(b))] + c[:, t]
            i = int(o.argmin()); w = [i]
            for b in L[::-1]: i = int(b[i]); w.append(i)
            return w[::-1], float(o.min())
        ro = np.array(ROLL, float); z = len(ROLL) // 2
        c = np.stack([C[q].min(0) for q in range(len(ROLL))]) + (ro[:, None] / 45) ** 2
        c[:, 0] = c[:, -1] = 1e7; c[z, 0] = c[z, -1] = 0
        w, _ = way(c, lambda t: ((ro[:, None] - ro[None]) / 14) ** 2)
        d = zero(); ev = lambda x: np.convolve(np.pad(x, 3, mode='edge'), np.array([1, 2, 3, 4, 3, 2, 1]) / 16, 'valid')
        d['sr'] = Rs[..., 2] * T_(np.radians(ev(ro[w])))[:, None]
        T = np.arange(n); c = np.stack([C[w[t]][:, t] for t in T], 1)
        e = np.stack([E[w[t]][:, t] for t in T], 1); h = np.stack([H[w[t]][:, t] for t in T], 1)
        i0 = int(np.flatnonzero(K == 0)[0]); c[:, 0] = c[:, -1] = 1e7; c[i0, 0] = c[i0, -1] = 0
        sw = (np.maximum(np.abs((K[:, None] - K[None, :] + 180) % 360 - 180) - 20, 0) / 10) ** 2
        v, total = way(c, lambda t: (np.linalg.norm(e[:, None, t - 1] - e[None, :, t], axis=-1) / .05) ** 2 + sw + (np.maximum(np.abs(h[:, None, t - 1] - h[None, :, t]) - 25, 0) / 6) ** 2)
        d['eth'][:, 0] = T_(np.radians(ev(np.degrees(np.unwrap(np.radians(K[v]))))))
    return d, total

def move(a, b, A, B, m, base, t, d0, iters=380):
    n = m['n']; k = torch.minimum(t * FPS, (n - 1) - t * FPS); mask = ramp(k, 0, 6)[:, None]
    planted = {}
    for s in 'RL':
        p = base['ball' + s]; planted[s] = ((torch.cat([p[1:] - p[:-1], p[-1:] * 0]).norm(dim=-1) < .002) & (base['air' + s] < .006)).float()
    aim = ramp(t, m['line'], m['line'] + .15) * (t < m['hit'] + .02) if m['kind'] == 'thrust' else None
    def cost(q, d, add):
        possible(q, add)
        held = lambda x: torch.cat([x[:1]] * 3 + [x] + [x[-1:]] * 3)
        dd = lambda x: (x := held(x))[2:] - 2 * x[1:-1] + x[:-2]
        d3 = lambda x: (x := held(x))[3:] - 3 * x[2:-1] + 3 * x[1:-2] - x[:-3]
        add('smooth', (d3(q['cross']) / .008) ** 2); add('smooth', (d3(q['tip']) / .022) ** 2)
        add('smooth', (dd(q['pel']) / .004) ** 2); add('smooth', (d3(q['pel']) / .002) ** 2, .5)
        add('smooth', (dd(q['neck']) / .005) ** 2)
        for x, w in (('cross', .010), ('tip', .025), ('elR', .015), ('elL', .015), ('pel', .012)):
            add('ends', (torch.stack([q[x][1] - q[x][0], q[x][-1] - q[x][-2]]) / w) ** 2)
        for x, w in (('elR', .010), ('elL', .010), ('knR', .009), ('knL', .009), ('anR', .012), ('anL', .012)):
            add('smooth', (dd(q[x]) / w) ** 2, .6)
        for x, w in (('roll', .02), ('tiltR', .012), ('wrL', .010), ('hLa', .02), ('eth', .05), ('kth', .03), ('clR', .012), ('clL', .012), ('fy', .03), ('lf', .03), ('hd', .012)):
            add('smooth', (dd(d[x]) / w) ** 2, .5)
        for x, w in (('pel', .05), ('pt', rad(10)), ('s0', rad(9)), ('s1', rad(9)), ('s2', rad(9)), ('hd', rad(9)),
                     ('clR', rad(9)), ('clL', rad(9)), ('roll', rad(40)), ('tiltR', rad(6)), ('wrL', .03), ('hLa', rad(14)),
                     ('eth', rad(40)), ('kth', rad(18)), ('fy', rad(14)), ('lf', rad(12)), ('air', .02), ('foot', .08)):
            add('like', (d[x] / w) ** 2, .35)
        add('sword', rho(d['sw'] / .07), 1.2); add('sword', rho(d['sr'] / rad(14)), 1.)
        for j, s in enumerate('RL'):
            z = planted[s][:, None]
            add('stand', (d['foot'][:, 2 * j:2 * j + 2] / .002) ** 2 * z, 2.)
            add('stand', (d['air'][:, j] / .002) ** 2 * z[:, 0])
            add('stand', (pos(-(base['air' + s] + d['air'][:, j])) / .002) ** 2)
            add('lift', (pos(base['air' + s].clamp(max=.030) - base['air' + s] - d['air'][:, j]) / .004) ** 2 * (base['air' + s] > .012))
        both = planted['R'] * planted['L']
        add('balance', (pos(sway(q) - .03) / .025) ** 2 * (.02 + .6 * both))
        P, on = standing(q, [base['air' + s] + d['air'][:, j].detach() for j, s in enumerate('RL')])
        z = floor_point(q); add('carried', rho((z - under(P, z.detach())).norm(dim=-1) / .02) * on, 1.)
        A_ = [base['air' + s] + d['air'][:, j].detach() < .008 for j, s in enumerate('RL')]
        for j, s in enumerate('RL'):
            one = A_[j] & ~A_[1 - j]; add('load', (pos((q['kn' + s][..., :2] - z).norm(dim=-1) - .30) / .03) ** 2 * one)
        v = q['cross'] + q['Rs'][..., 2] * .55; v = (v[1:] - v[:-1]) * FPS
        e = (q['Rs'][1:] + q['Rs'][:-1]) / 2; sp = (v * v).sum(-1).add(1e-4).sqrt()
        if m['kind'] in ('cut', 'rise'):
            sg = m['edge_want']
            w = ramp(t[1:], m['sweep'][0] - .08, m['sweep'][0] + .05) * (sp.detach() / 2.5).clamp(0, 1)
            add('edge', (pos(.92 - sg * (v * e[..., 0]).sum(-1) / sp) / .12) ** 2 * w, 2.)
        if m['kind'] == 'thrust':
            z_ = e[..., 2]; tv = (q['tip'][1:] - q['tip'][:-1]) * FPS; ts = (tv * tv).sum(-1).add(1e-3).sqrt()
            add('line', (pos(.96 - (tv * z_).sum(-1) / ts) / .05) ** 2 * aim[1:] * (ts.detach() / 1.).clamp(0, 1), 1.)
    q, d, E = descend(base, cost, n, iters, d0, mask)
    return m, poses(q, A), E

def stations(): return {k: v['pose'] for k, v in json.load(open(FLOW / 'stations.json')).items()}
MARK = '# ---- ' + 'running'
SOLVER = hashlib.md5((HERE / 'messer_flow.py').read_text().split(MARK)[0].encode()).hexdigest()

# ---- running
# Extended Cgm 582 stations & strikes registered below MARK so SOLVER hash stays identical and all 96 base moves stay cached.
EXTRA_GUARDS = dict(
    Wacht=dict(
        german='Wacht', english='The Watch', lead='R', folio='Cgm 582 fol. 63v (left fig), 186r, 199r',
        pel=(0.00, 0.00, 0.83), yaw=22, lean=5,
        anR=(0.36, -0.13), anL=(-0.36, 0.13), fyR=6, fyL=58,
        cross=(0.26, -0.22, 1.54), blade=(0.14, 0.04, 0.99), edge=(0.99, 0.00, -0.14),
        wrL=(0.02, 0.21, -0.34),
    ),
    BasteiL=dict(
        german='Bastei (links vor)', english='Bastion (left lead)', lead='L', folio='Cgm 582 fol. 200r, 202v',
        pel=(0.00, 0.00, 0.80), yaw=-26, lean=8,
        anL=(0.36, 0.13), anR=(-0.36, -0.13), fyL=-6, fyR=-56,
        cross=(0.38, -0.16, 0.92), blade=(0.74, 0.06, -0.67), edge=(-0.67, 0.00, -0.74),
        wrL=(0.02, 0.21, -0.34),
    ),
    Sprechfenster=dict(
        german='Sprechfenster', english='Speaking Window', lead='L', folio='Cgm 582 fol. 64r (left fig)',
        pel=(0.00, 0.00, 0.81), yaw=-28, lean=7,
        anL=(0.38, 0.13), anR=(-0.38, -0.13), fyL=-6, fyR=-56,
        cross=(0.56, -0.10, 1.28), blade=(0.99, 0.04, 0.12), edge=(0.12, -0.18, -0.98),
        wrL=(0.02, 0.21, -0.34),
    ),
    HangenderOrt=dict(
        german='Hangender Ort', english='Hanging Point', lead='R', folio='Cgm 582 fol. 5v (left fig)',
        pel=(0.00, 0.00, 0.81), yaw=24, lean=7,
        anR=(0.38, -0.13), anL=(-0.38, 0.13), fyR=6, fyL=58,
        cross=(0.44, -0.06, 1.54), blade=(0.76, 0.08, -0.64), edge=(0.64, -0.20, 0.74),
        wrL=(0.02, 0.21, -0.34),
    ),
    GewappneteHand=dict(
        german='Gewappnete Hand', english='Half-Messer (Armed Hand)', lead='R', folio='Cgm 582 fol. 140r (left fig)',
        pel=(0.00, 0.00, 0.81), yaw=24, lean=7,
        anR=(0.38, -0.13), anL=(-0.38, 0.13), fyR=6, fyL=58,
        cross=(0.26, -0.22, 1.56), blade=(0.86, 0.20, -0.47), edge=(0.36, -0.52, 0.77),
        wrL=(-0.22, -0.48, 0.03),
    ),
)
GUARD_SPECS.update(EXTRA_GUARDS)
GUARDS[:] = list(GUARD_SPECS)
EXTRA_STRIKES = {
    # Zornhau Ort (descending wrath cut from Wacht straight into extended Long Point)
    ('Wacht', 'LangerOrt'): ('cut', 'Zornhau Ort', 1, None, 0.0),
    ('Wacht', 'SchrankhutL'): ('cut', 'Zornhau', 1, 'LangerOrt', 0.0),
    # Mittelhau (horizontal middle cut across ears/ribs)
    ('BasteiL', 'EberL'): ('cut', 'Mittelhau', 1, 'LangerOrt', 0.0),
    ('Wacht', 'EberL'): ('cut', 'Mittelhau', 1, 'LangerOrt', 0.0),
    # Umschlagen (short-edge snap over/around a bind to the face, Cgm 582 fol. 6r)
    ('HangenderOrt', 'StierL'): ('cut', 'Umschlagen', -1, None, 0.0),
    ('Wacht', 'StierL'): ('cut', 'Umschlagen', -1, None, 0.0),
    # Vier Schnitte / Schnitt (close-range slicing action from hanging point into low Boar)
    ('HangenderOrt', 'EberL'): ('cut', 'Schnitt (Vier Schnitte)', 1, None, 0.0),
    ('HangenderOrt', 'EberR'): ('cut', 'Schnitt (Vier Schnitte)', 1, None, 0.0),
    # Fehlen / Verführen (feinting high from Wacht and dropping low to right Boar)
    ('Wacht', 'EberR'): ('cut', 'Fehlen / Verführen', 1, None, 0.0),
    # Durchwechseln (changing through under opponent's beat from Sprechfenster to Langer Ort, Cgm 582 fol. 64r)
    ('Sprechfenster', 'LangerOrt'): ('thrust', 'Durchwechseln', 1, None, 0.0),
    # Abnehmen (lifting off a hard bind from Sprechfenster to high Left Bull)
    ('Sprechfenster', 'StierL'): ('rise', 'Abnehmen', 1, None, 0.0),
    # Rising Unterhau / Absetzen from Left-Lead Bastei
    ('BasteiL', 'Luginsland'): ('rise', 'Unterhau', -1, 'LangerOrt', 0.0),
    ('BasteiL', 'Sprechfenster'): ('rise', 'Ansetzen / Langer Ort', -1, None, 0.0),
    ('BasteiL', 'LangerOrt'): ('thrust', 'Stich (Langer Ort)', 1, None, 0.0),
    # Gewappnete Hand (Half-Messer short-point thrust, Cgm 582 fol. 140r)
    ('GewappneteHand', 'LangerOrt'): ('thrust', 'Halbmesser Stich', 1, None, 0.0),
}
STRIKES.update(EXTRA_STRIKES)

_orig_plan = plan
def plan(a, b, A, B, *args, **kwargs):
    m, o, t = _orig_plan(a, b, A, B, *args, **kwargs)
    n = len(t); T_tot = float(t[-1]); tn = t.numpy().astype(float)
    # Custom horizontal mid-line sweep for Mittelhau (BasteiL -> EberL) and under-blade dip for Durchwechseln (Sprechfenster -> LangerOrt)
    if (a, b) in (('BasteiL', 'EberL'), ('Sprechfenster', 'LangerOrt')):
        PA, PB = pull(A), pull(B)
        mv2 = torch.cat([T_(m['shift']), V(0.)])
        R = rz(o['yaw'] + math.pi / 2) @ o['Rp']; mid = o['pel']; prev = 0
        for j, z in enumerate(J): mid = mid + R[..., 2] * (z - prev); prev = z; R = R @ o[f'S{j}']
        mid = (mid + R[..., 2] * (SHO[2] - J[2])).numpy().astype(float)
        f = -R[..., 1].numpy().astype(float)
        turn_ = np.unwrap(np.arctan2(f[:, 1], f[:, 0]))
        Q = np.stack([np.stack([np.cos(turn_), -np.sin(turn_), 0 * turn_], -1),
                      np.stack([np.sin(turn_), np.cos(turn_), 0 * turn_], -1),
                      np.stack([0 * turn_, 0 * turn_, 0 * turn_ + 1], -1)], 1)
        Ts = float(t[-1]) * 0.90
        tn_c = np.minimum(tn, Ts)
        if (a, b) == ('BasteiL', 'EberL'):
            # Level horizontal cut at chest height from right (-Y) through center to left (+Y), long edge leading (+Y)
            t1, t2 = Ts * 0.36, Ts * 0.68
            r1 = turned((0.68, -0.73, 0.04), (0.73, 0.68, 0.00)).numpy()
            r2 = turned((0.96, 0.28, 0.06), (-0.28, 0.96, 0.00)).numpy()
            ks = [
                (0., PA['cross'].numpy() - mid[0], PA['Rs'].numpy()),
                (t1, np.array([0.36, -0.34, -0.14]), r1),
                (t2, np.array([0.52,  0.04, -0.14]), r2),
                (Ts, (PB['cross'] + mv2).numpy() - mid[-1], PB['Rs'].numpy()),
            ]
        else:
            # Durchwechseln: dip point cleanly down & right under opponent's beat (keeping long edge downward), then shoot straight into LangerOrt
            t1 = Ts * 0.44
            r1 = turned((0.78, -0.26, -0.57), (-0.57, -0.18, -0.80)).numpy()
            ks = [
                (0., PA['cross'].numpy() - mid[0], PA['Rs'].numpy()),
                (t1, np.array([0.46, -0.18, -0.26]), r1),
                (Ts, (PB['cross'] + mv2).numpy() - mid[-1], PB['Rs'].numpy()),
            ]
        ks = [(x, c @ Q[min(n - 1, int(round(x * FPS)))], Q[min(n - 1, int(round(x * FPS)))].T @ r_) for x, c, r_ in ks]
        spin_arg = args[2] if len(args) > 2 else kwargs.get('spin', 0)
        Rs_, turn = blade(ks, soft(tn_c, Ts), spin_arg)
        o['Rs'] = T_(Q) @ Rs_; m['turn'] = turn
        tk = np.array([x[0] for x in ks])
        rel = np.array([x[1] for x in ks]); ln = np.linalg.norm(rel, axis=1); dr = rel / ln[:, None]
        u = nrm(PchipInterpolator(tk, dr)(soft(tn_c, Ts))); l = PchipInterpolator(tk, ln)(soft(tn_c, Ts))
        u = np.einsum('tij,tj->ti', Q, u)
        o['cross'] = T_(mid + u * l[:, None])
    # Swing left arm cleanly around outside of left hip (+X_ch) whenever crossing between back (+Y_ch) and Half-Messer front (-Y_ch)
    if float(o['offL'][0, 1] * o['offL'][-1, 1]) < 0:
        s = ramp(t, 0.0, T_tot)
        arc = torch.sin(math.pi * s)
        o['offL'] = o['offL'].clone()
        o['offL'][:, 0] = o['offL'][:, 0] + 0.48 * arc
        o['offL'][:, 2] = o['offL'][:, 2] + 0.04 * arc
        still = {k: torch.zeros(n, v) for k, v in VEC.items()}
        q = push(o, still)
        loc = lambda v: (v[..., None, :] @ q['Rch'])[..., 0, :]
        u = loc(unit(q['wrL'] - q['shL'])).double()
        def ends(P):
            C, S_ = T_(P['Rch']), T_(P['shL']); v = unit(T_(P['wrL']) - S_); h = unit(T_(P['elL']) - S_)
            h = h - v * (h * v).sum(); return unit((unit(h) if h.norm() > .02 else T_(P['enL'])) @ C).double()
        N = [ends(A)]
        for i in range(1, n):
            k_ = torch.linalg.cross(u[i - 1], u[i]); c = (u[i - 1] * u[i]).sum(); v = N[-1]
            v = v + torch.linalg.cross(k_, v) + torch.linalg.cross(k_, torch.linalg.cross(k_, v)) / (1 + c).clamp(min=1e-4)
            v = v - u[i] * (v * u[i]).sum(); N.append(v / v.norm())
        z = ends(B); d = math.atan2(float((z * torch.linalg.cross(u[-1], N[-1])).sum()), float((z * N[-1]).sum()))
        o['refL'] = torch.stack(N).float(); o['ethL'] = d * s
    return m, o, t

_orig_ease = ease
def ease(n):
    if n != 'GewappneteHand':
        return _orig_ease(n)
    """Solve GewappneteHand (Half-Messer) with left palm directly bracing the blade flat/spine (0 floating gap) and 0 human.py faults."""
    p = seed(n)
    b = {k: T_(v)[None] if not torch.is_tensor(v) else v[None] for k, v in pull(p).items()}
    r = {k: T_(p[k])[None] for k in TENSORS}
    starts = ((0, 0), (35, 0), (-35, 0), (80, 0), (-80, 0))
    def cost(q, d, add):
        # Use standard right-arm & body checks, skip ONLY blade-vs-handL repulsion so left hand can grip/brace the blade flat!
        a = possible(q, add, arm='R')
        # Still enforce left-arm anatomical limits, reach, and body clearance (everything except blade-vs-handL)
        for k, x in a.items():
            if not k.endswith('.L'): continue
            bk = k.split('.')[0]
            if bk in LIM:
                lo, hi = LIM[bk]; w = .4 if 'shoulder' in bk and 'turn' not in bk else 2.
                e = torch.nan_to_num((pos(x - hi) + pos(lo - x)) / w, nan=0.); add('limit', e ** 2 + e)
        P = parts(q)
        for b_, R_, p_ in (('chest', q['Rch'], q['Jsp'][2]), ('ribs', q['Rsp'][1], q['Jsp'][1]), ('waist', q['Rsp'][0], q['Jsp'][0]),
                           ('pelvis', q['Rpel'], q['pel']), ('head', q['Rhead'], q['headj']), ('neck', q['Rch'], q['neck'])):
            for x in ('fore', 'hand') + (('arm',) if b_ in ('head', 'neck') else ()):
                v = pos(RT[x] - .002 - inside(P[x + 'L'], b_, R_, p_)); add('through', (v / .006) ** 2 + v / .006)
        add('reach', (pos((q['wrL'] - q['shL']).norm(dim=-1) - .982 * (UARM + FARM)) / .004) ** 2)
        add('reach', (q['kovL'] / .003) ** 2 + (pos((q['anL'] - q['hiL']).norm(dim=-1) - .992 * (THIGH + SHIN)) / .004) ** 2)
        # Pull left palm center (haL) directly onto the mid-blade flat (+0.34 m along blade, +0.018 m on +Y flat surface)
        target_palm = q['cross'] + q['Rs'][..., 2] * 0.34 + q['Rs'][..., 1] * 0.018
        add('gripL', ((q['haL'] - target_palm) / 0.008) ** 2, 4.0)
        # Keep left wrist slightly below/beside blade so hand wraps naturally onto the flat
        target_wr = target_palm - q['Rs'][..., 2] * 0.02 + q['Rs'][..., 1] * 0.035 - Z * 0.045
        add('gripL', ((q['wrL'] - target_wr) / 0.025) ** 2, 1.0)
        add('sword', (d['sw'] / .03) ** 2); add('sword', (d['sr'] / rad(6)) ** 2)
        for k, w in (('head', .02), ('pel', .025), ('neck', .025), ('knR', .03), ('knL', .03)):
            add('like', rho((q[k] - r[k]) / w))
        for k, w in (('foot', .02), ('fy', rad(8)), ('lf', rad(6)), ('air', .003), ('roll', rad(30)), ('tiltR', rad(18)),
                     ('hLa', rad(25)), ('clR', rad(8)), ('clL', rad(8)), ('pt', rad(8)),
                     ('s0', rad(8)), ('s1', rad(8)), ('s2', rad(8)), ('hd', rad(8)), ('kth', rad(14)), ('eth', rad(45))):
            add('like', (d[k] / w) ** 2, .4)
        for s in 'RL':
            add('ease', (pos(14 - a['elbow.' + s]) / 4) ** 2)
            add('ease', .6 * (pos(torch.nan_to_num(a['forearm_turn.' + s], nan=0.).abs() - 55) / 12) ** 2)
            add('ease', .6 * (pos(a['wrist_bend.' + s].abs() - 35) / 10) ** 2)
            add('ease', .6 * (pos(a['wrist_side.' + s] - 24) / 8) ** 2 + .6 * (pos(-14 - a['wrist_side.' + s]) / 8) ** 2)
            add('ease', .5 * (a['shoulder_turn.' + s] / 6) ** 2)
        add('balance', (pos(sway(q) - .02) / .015) ** 2)
    best = None; ways = []
    for e0, e1 in starts:
        d0 = {k: torch.zeros(1, m) for k, m in VEC.items()}
        d0['eth'][0] = T_([rad(e0), rad(e1)])
        x = descend(b, cost, 1, 500, d0)
        ways.append((e0, e1, round(sum(x[2].values()), 1)))
        best = min((x, best) if best else (x,), key=lambda y: sum(y[2].values()))
    q, d, E = best; o = poses(q, p)[0]
    f = test(dict(name=n, trim=[0, 8], fps=30, men=[[o] * 9]), deep=6, slack=.5)[0]
    jt = {k: round(float(v[0]), 1) for k, v in joints([o] * 2).items()
          if k[-2:] in ('.R', '.L') and k.split('.')[0] in ('elbow', 'forearm_turn', 'shoulder_turn', 'wrist_bend', 'wrist_side')}
    return n, o, f, round(float(sway(q)[0]) * 100, 1), ways, jt

stamp = lambda A, B: hashlib.md5((json.dumps([A, B]) + SOLVER).encode()).hexdigest()

def pack_messer(M):
    """Pack Messer poses identically to flow_page.pack, except offL/GL are chest-relative (Rch) for free left hand."""
    import base64
    QUATS = ['Rpel', 'S0', 'S1', 'S2', 'Rhead', 'Rs', 'clR', 'clL', 'GR', 'GL']
    VECS = ['pel', 'cross', 'offR', 'offL', 'enR', 'enL', 'kpR', 'kpL', 'anR', 'anL', 'ftR', 'ftL', 'lf']
    g = lambda k: np.array([r[k] for r in M], float)
    tr = lambda A, B: np.einsum('tji,tjk->tik', A, B)
    ty = lambda A, v: np.einsum('tji,tj->ti', A, v)
    S = [np.array([r['Rsp'][j] for r in M], float) for j in range(3)]
    P, C, Rs = g('Rpel'), g('Rch'), g('Rs')
    R = dict(Rpel=P, S0=tr(P, S[0]), S1=tr(S[0], S[1]), S2=tr(S[1], S[2]), Rhead=g('Rhead'), Rs=Rs,
             clR=tr(C, g('RclR')), clL=tr(C, g('RclL')), GR=tr(Rs, g('RhR')), GL=tr(C, g('RhL')))
    z = lambda k: np.c_[g(k)[:, :2], 0 * P[:, 0, 0]]
    V_ = dict(pel=g('pel'), cross=g('cross'), offR=ty(Rs, g('wrR') - g('cross')), offL=ty(C, g('wrL') - g('neck')),
              enR=ty(C, g('enR')), enL=ty(C, g('enL')), kpR=g('kpR'), kpL=g('kpL'),
              anR=g('anR'), anL=g('anL'), ftR=z('ftR'), ftL=z('ftL'), lf=np.c_[g('lf'), 0 * P[:, 0, 0]])
    a = np.concatenate([Ro.from_matrix(R[k]).as_quat() * 32767 for k in QUATS] + [V_[k] * 5000 for k in VECS], 1)
    return base64.b64encode(np.round(a).astype('<i2').tobytes()).decode()

def played(id, m, M):
    import subprocess, tempfile, verify
    with tempfile.NamedTemporaryFile('w', suffix='.json') as f:
        json.dump(dict(weapon='messer', fps=FPS,
                       guards={m['from']: dict(data=pack_messer([M[0], M[0]]))},
                       moves={id: {'from': m['from'], 'to': m['to'], 'length': m['T'], 'shift': m['shift'], 'data': pack_messer(M)}}), f)
        f.flush()
        r = subprocess.run(['node', str(HERE / 'guards' / 'run.js'), f.name, '60'],
                           input=json.dumps([dict(ids=[id])]), capture_output=True, text=True)
    if r.returncode: raise RuntimeError(r.stderr[-800:])
    y = json.loads(r.stdout); x = y['men']
    return test(dict(name=id, trim=[0, len(x[0]) - 1], fps=60, men=x), deep=12)[0] + [
        'FORCES  ' + f for f in verify.faults(verify.one(x[0], 60, (), True, [y['start'] + m['hit']] if m['kind'] in ('cut', 'rise') else [], m['kind'] == 'thrust'))
    ]

POINT = ('StierR', 'StierL', 'EberR', 'EberL', 'Bastei', 'LangerOrt')
def stray(a, b, M):
    if a not in POINT or b not in POINT: return 0.
    o = np.degrees(np.arccos(np.clip([x['Rs'][0][2] for x in M], -1, 1)))
    return max(0., float(o.max() - max(o[0], o[-1])))

GOOD = 500; SIZE = dict(RT)

def job(id, wide=0):
    a, b, *o = id.split('-'); S = stations(); A, B = S[a], S[b]; key = stamp(A, B); f = FLOW / f'{id}.json'; t0 = time.time(); old = None
    if f.exists() and (x := json.load(open(f))).get('key') == key:
        if not x['faults_text'] and not x.get('judged'):
            x['faults_text'] = played(id, x['plan'], x['men'][0]); x['judged'] = True; json.dump(x, open(f, 'w'))
        if not x['faults_text'] or not wide: return id, x['faults_text'], x['cost'], 0, x['way']
        old = x
    for k in SIZE: RT[k] = SIZE[k] + wide * (.008 if k in ('foot', 'shin') else .004)
    back = 'back' in o; tries = []; many = 4 + 2 * wide
    for plain in (False, True):
        if plain and kind(a, b) in ('change', 'thrust'): break
        L = []; seen = []; slow = pace(a, b, A, B, back, plain)
        for w, r, out in WAYS:
            near = a in POINT and b in POINT and w in (0, 4)
            if out and not near and [w, r] not in [x[1][:2] for x in sorted(L, key=lambda x: x[0])[:2]]: continue
            m, base, t = plan(a, b, A, B, back, w, r, out, plain, slow)
            if m['turn'] > math.radians(300) or not out and not near and any(float((base['Rs'] - x).abs().max()) < .25 for x in seen): continue
            if not out: seen.append(base['Rs'])
            half = {x: v[::2] for x, v in base.items()}; _, c = search(half, len(half['pel']), (-50, 0, 50))
            z = base['Rs'][:, :, 2]
            L.append((2 * c + 8 * float(torch.arccos((z[1:] * z[:-1]).sum(-1).clamp(-1, 1)).sum()) + 6 * m['turn'] + 15 * (out > 0), [w, r, out], m, base, t))
        L.sort(key=lambda x: x[0])
        L = sorted([(search(x[3], x[2]['n']), x) for j, x in enumerate(L) if j < many or a in POINT and b in POINT and x[1][0] in (0, 4)],
                   key=lambda y: y[0][1] + y[1][0] * .1)
        for (d0, c0), (_, w, m, base, t) in L[:many]:
            m, M, E = move(a, b, A, B, m, base, t, d0)
            f_ = test(dict(name=id, trim=[0, len(M) - 1], fps=FPS, men=[M]), deep=9)[0]
            f_ = f_ or played(id, m, M)
            tries.append((len(f_) * 1000 + sum(E.values()) + 15 * stray(a, b, M), w, m, M, E, f_))
            if not f_ and tries[-1][0] < GOOD: break
        if any(not x[5] for x in tries): break
    c, way, m, M, E, f_ = min(tries, key=lambda x: x[0])
    if old and 0 < len(old['faults_text']) < len(f_): return id, old['faults_text'], old['cost'], time.time() - t0, old['way']
    json.dump(dict(key=key, judged=not f_, name=id, weapon='messer', way=way, plan=m,
                   cost={k: round(v, 1) for k, v in E.items()}, faults_text=f_, fps=FPS, trim=[0, len(M) - 1], men=[M]), open(f, 'w'))
    return id, f_, {k: round(v, 1) for k, v in E.items()}, time.time() - t0, way

def ids():
    S = stations()
    return [f'{a}-{b}{x}' for a in GUARDS for b in GUARDS if a != b
            for x in (('', '-back') if kind(a, b) == 'change' and lead(S[a]) != lead(S[b]) else ('',))]

if __name__ == '__main__':
    FLOW.mkdir(parents=True, exist_ok=True); av = sys.argv[1:]; ctx = mp.get_context('spawn')
    say = lambda f: ''.join(f'\n     {x}' for x in f)
    if 'stations' in av:
        N = [x for x in av if x in GUARD_SPECS] or GUARDS
        with ProcessPoolExecutor(min(8, len(N)), mp_context=ctx) as P: R = list(P.map(ease, N))
        old = json.load(open(FLOW / 'stations.json')) if len(N) < len(GUARDS) and (FLOW / 'stations.json').exists() else {}
        json.dump({**old, **{n: dict(pose=o, sway_cm=sw, faults=f) for n, o, f, sw, *_ in R}}, open(FLOW / 'stations.json', 'w'))
        for n, o, f, sw, wy, jt in R:
            print(f'{n:13s} {len(f)} faults, sway {sw:.1f} cm | {jt}' + say(f))
        sys.exit()
    show = lambda r: print(f'{r[0]:28s} {r[3]:4.0f}s way {r[4]} {len(r[1])} faults, ' + ', '.join(f'{k} {v:.0f}' for k, v in r[2].items() if v >= 1) + say(r[1]), flush=True)
    WIDE = max([int(x[3:] or 1) for x in av if x[:3] == 'fix'], default=0)
    L = ids() if {'all', 'fix'} & {x.rstrip('0123456789') for x in av} else [x for x in av if '-' in x and not x.startswith('-')]
    if L:
        with ProcessPoolExecutor(min(int(os.environ.get('POOL', 10)), len(L)), mp_context=ctx) as P:
            for r in as_completed([P.submit(job, x, WIDE) for x in L]): show(r.result())
