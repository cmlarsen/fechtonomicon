# Fechtonomicon

React Native / Expo app for studying HEMA fencing terminology via flashcards and quizzes. Supports four longsword traditions (Fiore, Meyer, Liechtenauer, Vadi).

## Commands

```bash
yarn start              # Expo dev server
yarn ios                # Run on iOS simulator
yarn android            # Run on Android
yarn web                # Run in browser

yarn test               # Jest watch mode
yarn test:ci            # Jest CI (no watch)

yarn typecheck          # tsc --noEmit
yarn lint               # Biome lint check
yarn format:check       # Biome format check
yarn validate           # format:check + lint + typecheck (runs as precommit)
yarn validate:fix       # Auto-fix lint/format issues

yarn build:ios          # Bump version + build iOS (EAS)
yarn build:android      # Build Android (EAS)
```

## Architecture

**State**: Zustand store (`src/store/termStore.ts`) holds `allCards` and `selectedDisciplines`. Only `selectedDisciplines` is persisted via AsyncStorage. Legacy `'german-longsword'` normalizes to `'meyer-longsword'` on hydration.

**Data loading**: `src/hooks/useCardLoader.ts` imports all four JSON files statically and loads them once on mount via a ref guard. Each card's `discipline` field is derived from its ID prefix at load time.

**Data registry**: `src/config/dataRegistry.ts` is the single source of truth for available disciplines. To add a new discipline: add an entry to `DATA_REGISTRY`, add the JSON file under `assets/data/`, and extend the `Discipline` union type in `src/types/term.ts`.

**Quiz generation**: `src/utils/quizUtils.ts` builds multiple-choice questions using Fisher-Yates shuffle. Wrong answer options prefer cross-discipline terms; falls back to same-discipline if needed. `replaceTermReferences()` strips terminology from wrong answers to avoid giving hints.

**Storage service**: `src/services/storage.ts` wraps AsyncStorage for viewed cards, discipline selection, last-shown card, and user ID. All reads return safe defaults on error.

**Platform navigation**: `src/navigation/AppNavigator.native.tsx` (bottom tabs + drawer) and `src/navigation/AppNavigator.web.tsx` are selected by Metro at build time.

## Tech Stack

- **React Native 0.81.5**, **Expo 54**, **TypeScript 5.9** (strict)
- **Zustand 4** — state management
- **Biome** — linting and formatting (single quotes, 2-space indent, 100-char line width)
- **Jest + jest-expo** — tests in `__tests__/`
- **PostHog** — analytics (quiz answer events)

## Data Format

Each file in `assets/data/` has the shape:
```json
{
  "meta": { "title": "..." },
  "records": [{ "id": "prefix.term_name", ... }]
}
```
IDs must start with the discipline's `idPrefix` from the registry (e.g., `"italian.long."`). The `discipline` field on `Term` is not stored in JSON — it's computed from the ID prefix at load time.

## Non-obvious

- `yarn build:ios` calls `bump-version` first; don't run the build script directly.
- Web builds require `node scripts/fix-web-build.js` after export (handled by `yarn build:web`).
- The GitHub Actions workflow (`quality.yml`) runs `format:check`, `lint`, `typecheck`, and `test:ci` on push and PRs.
