import { existsSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import german from '../../assets/data/german-longsword-data.json';
import italian from '../../assets/data/italian-longsword-data.json';
import { TERM_FIGURES } from '../../src/figure/termFigures';

const poseDir = join(__dirname, '../../assets/figure/poses');
const cardIds = new Set([...german.records, ...italian.records].map((r) => r.id));
const entries = Object.entries(TERM_FIGURES);

describe('TERM_FIGURES', () => {
  it.each(entries)('%s is a real card with real poses', (id, views) => {
    expect(cardIds.has(id)).toBe(true);
    for (const view of views) {
      if (view.pose) expect(existsSync(join(poseDir, `${view.pose}.json`))).toBe(true);
    }
    if (views.length > 1) expect(new Set(views.map((v) => v.label)).size).toBe(views.length);
  });

  it('ships no pose that no card uses', () => {
    const used = new Set(entries.flatMap(([, views]) => views.map((v) => v.pose)));
    const shipped = readdirSync(poseDir).map((f) => f.replace('.json', ''));
    expect(shipped.filter((p) => !used.has(p as never))).toEqual([]);
  });
});
