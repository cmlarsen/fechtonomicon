import pflugJson from '../../assets/figure/poses/Pflug.json';
import tagJson from '../../assets/figure/poses/Tag.json';
import rigJson from '../../assets/figure/rig.json';
import { decodePose, decodeRig, mixFigures, skin } from '../../src/figure/rig';

const rig = decodeRig(rigJson);
const [pflug] = decodePose(pflugJson);
const [tag] = decodePose(tagJson);
const points = (figure: typeof pflug) => {
  const out = new Float32Array(rig.vertexCount * 3);
  skin(rig, figure, out);
  return out;
};
const largestGap = (a: Float32Array, b: Float32Array) =>
  a.reduce((worst, v, i) => Math.max(worst, Math.abs(v - b[i])), 0);

describe('figure rig', () => {
  it('stands on the floor at a man’s height', () => {
    const heights = points(pflug).filter((_, i) => i % 3 === 1);
    const low = heights.reduce((a, b) => Math.min(a, b));
    const high = heights.reduce((a, b) => Math.max(a, b));
    expect(low).toBeGreaterThan(-0.03);
    expect(low).toBeLessThan(0.03);
    expect(high).toBeGreaterThan(1.2);
    expect(high).toBeLessThan(2.6);
  });

  it('starts and ends a move exactly on the two poses', () => {
    expect(largestGap(points(mixFigures(rig, pflug, tag, 0)), points(pflug))).toBeLessThan(0.001);
    expect(largestGap(points(mixFigures(rig, pflug, tag, 1)), points(tag))).toBe(0);
  });
});
