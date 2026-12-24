import type { PoseData, RigData } from './types';

/** A pose with its vertices decoded. `q` is x, y, z, w per part, `t` the part's centre. */
export interface Figure {
  q: ArrayLike<number>;
  t: ArrayLike<number>;
  soft: ArrayLike<number>[];
}

export interface Rig {
  vertexCount: number;
  partCount: number;
  index: Uint16Array;
  material: Uint8Array;
  shade: Uint8Array;
  part: Uint8Array;
  zone: Uint8Array;
  local: Float32Array;
  sword: Float32Array;
  tree: number[][];
  /** For a vertex on a part that bends: which one, and its place in that part's list. Otherwise -1. */
  softPart: Int8Array;
  softIndex: Uint16Array;
}

const SCALE = 1 / 2e4;

const bytes = (text: string) => Uint8Array.from(atob(text), (c) => c.charCodeAt(0));
const shorts = (text: string) => new Int16Array(bytes(text).buffer);
const metres = (text: string) => Float32Array.from(shorts(text), (v) => v * SCALE);

export function decodeRig(data: RigData): Rig {
  const n = data.vertexCount;
  const part = bytes(data.part);
  const softPart = new Int8Array(n).fill(-1);
  const softIndex = new Uint16Array(n);
  const counts = data.soft.map(() => 0);
  for (let i = 0; i < n; i++) {
    const s = data.soft.indexOf(part[i]);
    softPart[i] = s;
    if (s >= 0) softIndex[i] = counts[s]++;
  }
  return {
    vertexCount: n,
    partCount: data.partCount,
    index: new Uint16Array(bytes(data.index).buffer),
    material: bytes(data.material),
    shade: bytes(data.shade),
    part,
    zone: bytes(data.zone),
    local: metres(data.local),
    sword: metres(data.sword),
    tree: data.tree,
    softPart,
    softIndex,
  };
}

export const decodePose = (data: PoseData): Figure[] =>
  data.figures.map((f) => ({ q: f.q, t: f.t, soft: f.soft.map(metres) }));

const tmp = [0, 0, 0];

/** Turn a point by the quaternion of part `c`. Returns a shared array: read it before the next call. */
function rotate(q: ArrayLike<number>, c: number, x: number, y: number, z: number) {
  const a = q[c * 4];
  const b = q[c * 4 + 1];
  const d = q[c * 4 + 2];
  const w = q[c * 4 + 3];
  const u = b * z - d * y + w * x;
  const v = d * x - a * z + w * y;
  const s = a * y - b * x + w * z;
  tmp[0] = x + 2 * (b * s - d * v);
  tmp[1] = y + 2 * (d * u - a * s);
  tmp[2] = z + 2 * (a * v - b * u);
  return tmp;
}

/** Write the figure's vertices into `out`, turned from Blender's z-up to y-up. */
export function skin(rig: Rig, figure: Figure, out: Float32Array) {
  for (let i = 0; i < rig.vertexCount; i++) {
    const c = rig.part[i];
    const s = rig.softPart[i];
    const from = s < 0 ? rig.local : figure.soft[s];
    const k = (s < 0 ? i : rig.softIndex[i]) * 3;
    const v = rotate(figure.q, c, from[k], from[k + 1], from[k + 2]);
    out[i * 3] = v[0] + figure.t[c * 3];
    out[i * 3 + 1] = v[2] + figure.t[c * 3 + 2];
    out[i * 3 + 2] = -v[1] - figure.t[c * 3 + 1];
  }
}

function slerp(
  a: ArrayLike<number>,
  b: ArrayLike<number>,
  c: number,
  t: number,
  out: Float64Array
) {
  let dot = 0;
  for (let j = c * 4; j < c * 4 + 4; j++) dot += a[j] * b[j];
  const sign = dot < 0 ? -1 : 1;
  const angle = Math.acos(Math.min(1, Math.abs(dot)));
  const sin = Math.sin(angle);
  const ka = sin < 1e-4 ? 1 - t : Math.sin((1 - t) * angle) / sin;
  const kb = (sin < 1e-4 ? t : Math.sin(t * angle) / sin) * sign;
  let length = 0;
  for (let j = c * 4; j < c * 4 + 4; j++) {
    out[j] = ka * a[j] + kb * b[j];
    length += out[j] * out[j];
  }
  length = Math.sqrt(length);
  for (let j = c * 4; j < c * 4 + 4; j++) out[j] /= length;
}

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

/**
 * A pose between two others. Parts turn about their joints, walking the tree from the trunk out, so limbs swing
 * instead of shrinking. Whatever a joint gives by in the two poses is blended in, so both ends are exact.
 */
export function mixFigures(rig: Rig, a: Figure, b: Figure, t: number): Figure {
  if (t >= 1) return b;
  const q = new Float64Array(rig.partCount * 4);
  const pos = new Float64Array(rig.partCount * 3);
  for (let c = 0; c < rig.partCount; c++) slerp(a.q, b.q, c, t, q);
  const start = rig.tree[0][0] * 3;
  for (let j = start; j < start + 3; j++) pos[j] = lerp(a.t[j], b.t[j], t);
  for (const [p, c, ux, uy, uz, vx, vy, vz] of rig.tree) {
    const offset = (rot: ArrayLike<number>) => {
      const [x, y, z] = rotate(rot, p, ux, uy, uz);
      const v = rotate(rot, c, vx, vy, vz);
      return [x - v[0], y - v[1], z - v[2]];
    };
    const now = offset(q);
    const inA = offset(a.q);
    const inB = offset(b.q);
    for (let j = 0; j < 3; j++) {
      const gapA = a.t[c * 3 + j] - a.t[p * 3 + j] - inA[j];
      const gapB = b.t[c * 3 + j] - b.t[p * 3 + j] - inB[j];
      pos[c * 3 + j] = pos[p * 3 + j] + now[j] + lerp(gapA, gapB, t);
    }
  }
  const soft = b.soft.map((to, s) => {
    const out = new Float32Array(to.length);
    for (let i = 0; i < out.length; i++) out[i] = lerp(a.soft[s][i], to[i], t);
    return out;
  });
  return { q, t: pos, soft };
}
