import { memo, useCallback, useEffect, useRef, useState } from 'react';
import { Platform, ScrollView, StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { useTermStore } from '../store/termStore';
import { borderRadius, colors, fontFamily, fontSize, spacing } from '../theme/tokens';
import type { Term } from '../types/term';
import { rgba } from '../utils/colorUtils';
import { InterpretationTabs } from './InterpretationTabs';
import { LinkedText } from './LinkedText';
import { Pager } from './Pager';
import { SectionDivider } from './SectionDivider';
import { SourceLinks } from './SourceLinks';
import { TermFigure } from './TermFigure';
import { VideoSection } from './VideoEmbed';

interface TermCardProps {
  card: Term | undefined;
  onTermPress?: (cardId: string) => void;
  onPrev?: () => void;
  onNext?: () => void;
  canGoPrev?: boolean;
  canGoNext?: boolean;
}

interface Selection {
  cardId: string;
  id: string | undefined;
}

const findInterpretation = (card: Term, selection: Selection | undefined) =>
  selection?.cardId === card.id
    ? card.interpretations?.find(({ id }) => id === selection.id)
    : undefined;

export const TermCard = memo<TermCardProps>(
  ({ card, onTermPress, onPrev, onNext, canGoPrev = false, canGoNext = false }) => {
    const allCards = useTermStore((state) => state.allCards);
    const scrollViewRef = useRef<ScrollView>(null);
    // Stored with the card ID so that moving to another card shows its main text
    const [selection, setSelection] = useState<Selection>();

    const handleTermPress = useCallback(
      (cardId: string) => {
        if (onTermPress) {
          onTermPress(cardId);
        }
      },
      [onTermPress]
    );

    const getTermFromId = useCallback((id: string) => {
      const parts = id.split('.');
      return parts[parts.length - 1].replace(/_/g, ' ');
    }, []);

    useEffect(() => {
      if (card?.id && scrollViewRef.current) {
        scrollViewRef.current.scrollTo({ y: 0, animated: true });
      }
    }, [card?.id]);

    if (!card) {
      return null;
    }

    const interpretation = findInterpretation(card, selection);
    // Only the name falls back to the card: a reading must never show another one's text
    const content = interpretation
      ? { originalTerm: card.originalTerm, englishTerm: card.englishTerm, ...interpretation }
      : card;
    const ignoreWords = [card.originalTerm, content.originalTerm];

    return (
      <View style={styles.container} testID="flashcard-container">
        <ScrollView
          ref={scrollViewRef}
          style={styles.scrollView}
          contentContainerStyle={styles.scrollContent}
          showsVerticalScrollIndicator={true}
          bounces={true}
        >
          <View style={styles.content}>
            <TermFigure card={card} />
            <View style={styles.header}>
              <View style={styles.titleContainer}>
                <Text selectable style={styles.originalTerm}>
                  {content.originalTerm}
                </Text>
                <Text selectable style={styles.englishTerm}>
                  {content.englishTerm}
                </Text>
              </View>
            </View>

            <InterpretationTabs
              mainLabel={card.interpretationLabel ?? 'Main'}
              interpretations={card.interpretations}
              selectedId={interpretation?.id}
              onSelect={(id) => setSelection({ cardId: card.id, id })}
            />

            {content.attribution && (
              <Text selectable style={styles.attribution}>
                {content.attribution}
              </Text>
            )}

            <View style={styles.briefContent}>
              {content.briefDescription && (
                <>
                  <SectionDivider label="DESCRIPTION" ornament="❦" />
                  <LinkedText
                    text={content.briefDescription}
                    allCards={allCards}
                    onTermPress={handleTermPress}
                    style={styles.briefDescription}
                    card={card}
                    fieldName="Description"
                    interpretationId={interpretation?.id}
                    ignoreWords={ignoreWords}
                  />
                </>
              )}

              {content.briefApplication && (
                <>
                  <SectionDivider label="APPLICATION" ornament="⚔" />
                  <LinkedText
                    text={content.briefApplication}
                    allCards={allCards}
                    onTermPress={handleTermPress}
                    style={styles.briefDescription}
                    card={card}
                    fieldName="Application"
                    interpretationId={interpretation?.id}
                    ignoreWords={ignoreWords}
                  />
                </>
              )}
            </View>

            {card.videoLinks && card.videoLinks.length > 0 && (
              <>
                <SectionDivider label="VIDEOS" ornament="▶" />
                <VideoSection videoLinks={card.videoLinks} />
              </>
            )}

            {content.fullDescription && (
              <>
                <SectionDivider label="TECHNICAL DETAILS" ornament="⚙" />
                <LinkedText
                  text={content.fullDescription}
                  allCards={allCards}
                  onTermPress={handleTermPress}
                  style={styles.description}
                  card={card}
                  fieldName="Technical Details"
                  interpretationId={interpretation?.id}
                  ignoreWords={ignoreWords}
                />
              </>
            )}

            {content.fullApplication && (
              <>
                <SectionDivider label="DETAILED APPLICATION" ornament="📖" />
                <LinkedText
                  text={content.fullApplication}
                  allCards={allCards}
                  onTermPress={handleTermPress}
                  style={styles.description}
                  card={card}
                  fieldName="Detailed Application"
                  interpretationId={interpretation?.id}
                  ignoreWords={ignoreWords}
                />
              </>
            )}

            {card.related && card.related.length > 0 && (
              <>
                <SectionDivider label="RELATED CONCEPTS" ornament="⚜" />
                <View style={styles.chipContainer}>
                  {card.related.map((relatedId) => (
                    <TouchableOpacity
                      key={relatedId}
                      style={styles.chip}
                      onPress={() => handleTermPress(relatedId)}
                      activeOpacity={0.85}
                    >
                      <Text selectable style={styles.chipText}>
                        {getTermFromId(relatedId)}
                      </Text>
                    </TouchableOpacity>
                  ))}
                </View>
              </>
            )}

            {content.sources && content.sources.length > 0 && (
              <>
                <SectionDivider label="SOURCES" ornament="❧" />
                <SourceLinks sources={content.sources} />
              </>
            )}
          </View>
        </ScrollView>
        {Platform.OS !== 'web' && (
          <Pager onPrev={onPrev} onNext={onNext} canGoPrev={canGoPrev} canGoNext={canGoNext} />
        )}
      </View>
    );
  }
);

TermCard.displayName = 'TermCard';

const styles = StyleSheet.create({
  container: {
    flex: 1,
    width: '100%',
    backgroundColor: rgba(colors.parchment.light, 0.6),
  },
  scrollView: {
    flex: 1,
  },
  scrollContent: {
    flexGrow: 1,
  },
  content: {
    padding: spacing.md,
    paddingTop: spacing.xs,
    paddingBottom: spacing.xl,
  },
  header: {
    marginTop: spacing.md,
    marginBottom: spacing.md,
  },
  titleContainer: {
    alignItems: 'center',
  },
  originalTerm: {
    fontSize: fontSize.xxl,
    fontFamily: fontFamily.title,
    color: colors.iron.dark,
    textShadowColor: 'rgba(255, 255, 255, 0.8)',
    textShadowOffset: { width: 0, height: 1 },
    textShadowRadius: 1,
  },
  englishTerm: {
    fontSize: fontSize.lg,
    fontFamily: fontFamily.bodyMediumItalic,
    color: colors.iron.main,
  },
  attribution: {
    fontSize: fontSize.sm,
    fontFamily: fontFamily.bodyMediumItalic,
    color: colors.iron.main,
    textAlign: 'center',
  },
  briefContent: {
    flexShrink: 0,
  },
  badgeContainer: {
    flexDirection: 'row',
    gap: spacing.sm,
    marginTop: spacing.xs,
    justifyContent: 'center',
  },
  categoryBadge: {
    backgroundColor: colors.parchment.light,
    paddingVertical: spacing.xs,
    paddingHorizontal: spacing.md,
    borderRadius: borderRadius.round,
    borderWidth: 1.5,
    borderColor: colors.gold.main,
  },
  weaponBadge: {
    backgroundColor: colors.parchment.light,
    paddingVertical: spacing.xs,
    paddingHorizontal: spacing.md,
    borderRadius: borderRadius.round,
    borderWidth: 1.5,
    borderColor: colors.gold.dark,
  },
  badgeText: {
    color: colors.iron.main,
    fontSize: fontSize.xs,
    fontFamily: fontFamily.bodySemiBold,
    textTransform: 'uppercase',
    letterSpacing: 0.5,
  },
  briefDescription: {
    fontSize: fontSize.xl,
    lineHeight: fontSize.md * 1.4,
    fontFamily: fontFamily.body,
    color: colors.iron.main,
    marginBottom: spacing.md,
  },
  description: {
    fontSize: fontSize.lg,
    lineHeight: fontSize.md * 1.4,
    fontFamily: fontFamily.body,
    color: colors.iron.main,
    marginBottom: spacing.md,
  },
  chipContainer: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'center',
    marginBottom: spacing.md,
  },
  chip: {
    backgroundColor: colors.gold.light,
    paddingVertical: spacing.sm,
    paddingHorizontal: spacing.md,
    borderRadius: borderRadius.round,
    marginRight: spacing.sm,
    marginBottom: spacing.sm,
    borderWidth: 1,
    borderColor: colors.gold.dark,
    shadowColor: '#FFFFFF',
    shadowOffset: { width: 0, height: 1 },
    shadowOpacity: 0.8,
    shadowRadius: 1,
    elevation: 2,
  },
  chipText: {
    color: colors.iron.dark,
    fontSize: fontSize.sm,
    fontFamily: fontFamily.bodySemiBold,
    textTransform: 'capitalize',
  },
});
