import React from 'react';
import { StyleSheet, View } from 'react-native';
import { spacing } from '../theme/tokens';
import type { Interpretation } from '../types/term';
import { PrimaryButton, SecondaryButton } from './buttons';

interface InterpretationTabsProps {
  /** Label for the card's own text, always the first tab */
  mainLabel: string;
  interpretations: Interpretation[] | undefined;
  /** Undefined when the card's own text is showing */
  selectedId: string | undefined;
  onSelect: (id: string | undefined) => void;
}

export const InterpretationTabs: React.FC<InterpretationTabsProps> = ({
  mainLabel,
  interpretations,
  selectedId,
  onSelect,
}) => {
  if (!interpretations?.length) return null;

  const tabs: Array<{ id: string | undefined; label: string }> = [
    { id: undefined, label: mainLabel },
    ...interpretations,
  ];

  return (
    <View style={styles.container} accessibilityRole="tablist">
      {tabs.map(({ id, label }) => {
        const selected = id === selectedId;
        const TabButton = selected ? PrimaryButton : SecondaryButton;
        return (
          <TabButton
            key={id ?? 'main'}
            title={label}
            size="small"
            onPress={() => onSelect(id)}
            accessibilityRole="tab"
            aria-selected={selected}
          />
        );
      })}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    justifyContent: 'center',
    gap: spacing.sm,
    marginBottom: spacing.sm,
  },
});
