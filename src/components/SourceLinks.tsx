import React from 'react';
import { Linking, StyleSheet, Text, TouchableOpacity, View } from 'react-native';
import { colors, fontFamily, fontSize, spacing } from '../theme/tokens';
import type { SourceLink, SourceType } from '../types/term';

interface SourceLinksProps {
  sources: SourceLink[];
}

const SOURCE_TYPE_LABELS: Record<SourceType, string> = {
  text: 'Primary text',
  plate: 'Woodcut',
  manuscript: 'Manuscript',
  article: 'Article',
  video: 'Video',
};

const openSource = (url: string) => {
  Linking.openURL(url).catch((err) => {
    console.error('Failed to open source URL:', err);
  });
};

export const SourceLinks: React.FC<SourceLinksProps> = ({ sources }) => (
  <View style={styles.container}>
    {sources.map((source) => (
      <TouchableOpacity
        key={source.url}
        style={styles.source}
        onPress={() => openSource(source.url)}
        activeOpacity={0.7}
        accessibilityRole="link"
      >
        <Text style={styles.title}>{source.title}</Text>
        <Text style={styles.meta}>
          {[SOURCE_TYPE_LABELS[source.type], source.author, source.note]
            .filter(Boolean)
            .join(' · ')}
        </Text>
      </TouchableOpacity>
    ))}
  </View>
);

const styles = StyleSheet.create({
  container: {
    marginBottom: spacing.md,
  },
  source: {
    minHeight: 44,
    justifyContent: 'center',
    paddingVertical: spacing.xs,
  },
  title: {
    fontSize: fontSize.md,
    fontFamily: fontFamily.bodySemiBold,
    color: colors.burgundy.main,
    textDecorationLine: 'underline',
  },
  meta: {
    fontSize: fontSize.sm,
    fontFamily: fontFamily.body,
    color: colors.iron.main,
  },
});
