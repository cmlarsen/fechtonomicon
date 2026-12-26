import germanData from '../../assets/data/german-longsword-data.json';
import type { SourceLink, Term } from '../../src/types/term';

const SOURCE_TYPES = ['text', 'plate', 'manuscript', 'article', 'video'];
const records = germanData.records as Term[];

const expectValidSources = (sources: SourceLink[] = []) => {
  expect(sources.length).toBeGreaterThan(0);
  expect(new Set(sources.map((source) => source.url)).size).toBe(sources.length);
  for (const source of sources) {
    expect(source.title).toBeTruthy();
    expect(source.url).toMatch(/^https?:\/\//);
    expect(SOURCE_TYPES).toContain(source.type);
  }
};

describe('German longsword sources', () => {
  it.each(records.map((record) => [record.id, record] as const))(
    '%s links to the primary text and has valid, unique sources',
    (_id, { sources }) => {
      expect(sources?.some((source) => source.type === 'text')).toBe(true);
      expectValidSources(sources);
    }
  );
});

describe('German longsword interpretations', () => {
  const withReadings = records.filter((record) => record.interpretations);

  it.each(withReadings.map((record) => [record.id, record] as const))(
    '%s labels, attributes and sources every reading',
    (_id, { interpretationLabel, attribution, interpretations = [] }) => {
      expect(interpretationLabel).toBeTruthy();
      expect(attribution).toBeTruthy();
      expect(new Set(interpretations.map(({ id }) => id)).size).toBe(interpretations.length);
      for (const interpretation of interpretations) {
        expect(interpretation.label).toBeTruthy();
        expect(interpretation.attribution).toBeTruthy();
        expect(interpretation.briefDescription).toBeTruthy();
        expectValidSources(interpretation.sources);
      }
    }
  );
});
