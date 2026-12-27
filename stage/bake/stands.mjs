const round = (x) => Math.round(x * 1e6) / 1e6;
const stands = (R, fps) => {
  const out = [];
  for (const s of ['R', 'L']) {
    let from = 0;
    const still = R.map((r, i) => {
      const o = R[Math.max(i - 1, 0)],
        n = R[Math.min(i + 1, R.length - 1)];
      return (
        (Math.hypot(n[`ball${s}`][0] - o[`ball${s}`][0], n[`ball${s}`][1] - o[`ball${s}`][1]) *
          fps) /
          2 <
          0.12 && r[`an${s}`][2] < R[0][`an${s}`][2] + 0.05
      );
    });
    for (let i = 0; i <= R.length; i++) {
      if (still[i]) continue;
      if (i - from > 2) {
        const a = R[from],
          b = R[i - 1],
          mid = R[(from + i - 1) >> 1];
        out.push(
          [
            s,
            from / fps,
            i === R.length ? 1e3 : (i - 1) / fps,
            ...mid[`ball${s}`].slice(0, 2),
            ...[a, b].map((r) => Math.atan2(r[`ft${s}`][1], r[`ft${s}`][0])),
          ].map((x) => (typeof x === 'number' ? round(x) : x))
        );
      }
      from = i + 1;
    }
  }
  return out;
};
export const told = (m, R, fps) => ({
  turn: 0,
  hit: m.hit && ['cut', 'rise', 'thrust'].includes(m.kind) ? m.hit : -1,
  step: m.step ?? 'pass',
  stands: stands(R, m.fps ?? fps),
});
