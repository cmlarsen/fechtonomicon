import { memo, useCallback, useEffect, useState } from 'react';
import {
  Platform,
  StyleSheet,
  Text,
  TouchableOpacity,
  useWindowDimensions,
  View,
} from 'react-native';
import { loadPose } from '../figure/data';
import { FigureCanvas } from '../figure/FigureCanvas';
import { getTermFigures } from '../figure/termFigures';
import type { FigureScene } from '../figure/types';
import { borderRadius, colors, fontFamily, fontSize, spacing } from '../theme/tokens';
import type { Term } from '../types/term';

const SWORD_HEIGHT = 170;
const HINT =
  Platform.OS === 'web' && typeof navigator !== 'undefined' && !navigator.maxTouchPoints
    ? 'Drag to turn, Ctrl + scroll to zoom'
    : 'Drag to turn, pinch to zoom';

interface TermFigureProps {
  card: Term;
}

/**
 * The 3D figure above a card's title. Cards without one get nothing. Once shown, the canvas stays mounted at
 * no height, so that paging to the next guard moves the figure instead of loading it again.
 */
export const TermFigure = memo<TermFigureProps>(({ card }) => {
  const { height: windowHeight } = useWindowDimensions();
  const views = getTermFigures(card.id);
  const [choice, setChoice] = useState({ cardId: card.id, index: 0 });
  const [scene, setScene] = useState<FigureScene>();
  const [everShown, setEverShown] = useState(!!views);
  const [failed, setFailed] = useState(false);
  const [moved, setMoved] = useState(false);
  const [resetCount, setResetCount] = useState(0);

  const index = choice.cardId === card.id ? choice.index : 0;
  const view = views?.[index];

  useEffect(() => {
    if (!view) return;
    setEverShown(true);
    if (view.sword) {
      setScene({ sword: view.sword });
      return;
    }
    let stale = false;
    loadPose(view.pose)
      .then((pose) => {
        if (!stale) setScene({ pose });
      })
      .catch(() => {
        if (!stale) setFailed(true);
      });
    return () => {
      stale = true;
    };
  }, [view]);

  const handleFail = useCallback(() => setFailed(true), []);
  const handleReset = useCallback(() => setResetCount((n) => n + 1), []);

  if (failed || (!everShown && !view)) return null;

  const tall = Math.round(Math.min(400, Math.max(240, windowHeight * 0.38)));
  const two = !!view?.pose && /^(MA|FP)_/.test(view.pose);

  return (
    <View style={view ? styles.container : styles.hidden} testID="term-figure">
      <View style={{ height: view?.sword ? SWORD_HEIGHT : tall }}>
        <FigureCanvas
          scene={scene}
          resetCount={resetCount}
          label={`3D figure: ${card.originalTerm}`}
          onMoved={setMoved}
          onFail={handleFail}
        />
      </View>
      <View style={styles.row}>
        {moved ? (
          <TouchableOpacity onPress={handleReset} hitSlop={12} accessibilityRole="button">
            <Text style={styles.reset}>Reset view</Text>
          </TouchableOpacity>
        ) : (
          <Text style={styles.hint}>{HINT}</Text>
        )}
      </View>
      {views && views.length > 1 && (
        <View style={styles.chips}>
          {views.map((v, i) => (
            <TouchableOpacity
              key={v.label}
              style={[styles.chip, i === index && styles.chipOn]}
              onPress={() => setChoice({ cardId: card.id, index: i })}
              accessibilityRole="button"
              accessibilityState={{ selected: i === index }}
            >
              <Text style={[styles.chipText, i === index && styles.chipTextOn]}>{v.label}</Text>
            </TouchableOpacity>
          ))}
        </View>
      )}
      {view?.source && (
        <Text selectable style={styles.source}>
          {two ? `The pale figure makes the play. After ${view.source}` : `After ${view.source}`}
        </Text>
      )}
    </View>
  );
});

TermFigure.displayName = 'TermFigure';

const styles = StyleSheet.create({
  container: {
    marginTop: spacing.sm,
  },
  hidden: {
    height: 0,
    overflow: 'hidden',
  },
  row: {
    minHeight: 24,
    alignItems: 'center',
    justifyContent: 'center',
  },
  hint: {
    fontSize: fontSize.sm,
    fontFamily: fontFamily.bodyItalic,
    color: colors.iron.main,
  },
  reset: {
    fontSize: fontSize.sm,
    fontFamily: fontFamily.bodySemiBold,
    color: colors.burgundy.main,
    textDecorationLine: 'underline',
  },
  chips: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'center',
    gap: spacing.sm,
    marginTop: spacing.sm,
  },
  chip: {
    paddingVertical: spacing.sm,
    paddingHorizontal: spacing.md,
    borderRadius: borderRadius.round,
    borderWidth: 1,
    borderColor: colors.gold.dark,
    backgroundColor: colors.parchment.light,
  },
  chipOn: {
    backgroundColor: colors.burgundy.main,
    borderColor: colors.burgundy.main,
  },
  chipText: {
    fontSize: fontSize.sm,
    fontFamily: fontFamily.bodySemiBold,
    color: colors.iron.dark,
  },
  chipTextOn: {
    color: colors.parchment.light,
  },
  source: {
    marginTop: spacing.sm,
    textAlign: 'center',
    fontSize: fontSize.sm,
    fontFamily: fontFamily.bodyItalic,
    color: colors.iron.main,
  },
});
