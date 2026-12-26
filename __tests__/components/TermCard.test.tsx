import { fireEvent, render, screen } from '@testing-library/react-native';
import { Linking } from 'react-native';
import { SafeAreaProvider } from 'react-native-safe-area-context';
import { TermCard } from '../../src/components/TermCard';
import { useCorrectionModalStore } from '../../src/store/correctionModalStore';
import type { Term } from '../../src/types/term';

const mockCard: Term = {
  id: 'test-card',
  category: 'guard',
  weapon: 'longsword',
  originalTerm: 'Test Guard Original',
  englishTerm: 'Test Guard',
  briefDescription: 'This is a test description for the flashcard.',
  discipline: 'italian-longsword',
};

const initialMetrics = {
  frame: { x: 0, y: 0, width: 0, height: 0 },
  insets: { top: 0, left: 0, right: 0, bottom: 0 },
};

describe('TermCard Component', () => {
  it('should render card original term', () => {
    render(
      <SafeAreaProvider initialMetrics={initialMetrics}>
        <TermCard card={mockCard} />
      </SafeAreaProvider>
    );
    expect(screen.getByText('Test Guard Original')).toBeTruthy();
  });

  it('should render card description', () => {
    render(
      <SafeAreaProvider initialMetrics={initialMetrics}>
        <TermCard card={mockCard} />
      </SafeAreaProvider>
    );
    expect(screen.getByText('This is a test description for the flashcard.')).toBeTruthy();
  });

  it('should apply medieval styling', () => {
    const { getByTestId } = render(
      <SafeAreaProvider initialMetrics={initialMetrics}>
        <TermCard card={mockCard} />
      </SafeAreaProvider>
    );
    const container = getByTestId('flashcard-container');
    expect(container.props.style).toBeDefined();
  });

  it('should open a source link when tapped', () => {
    const openURL = jest.spyOn(Linking, 'openURL').mockResolvedValue(true);
    const url = 'https://example.com/folio';
    render(
      <SafeAreaProvider initialMetrics={initialMetrics}>
        <TermCard
          card={{
            ...mockCard,
            sources: [{ title: 'Test Folio', url, type: 'text', author: 'Test Author' }],
          }}
        />
      </SafeAreaProvider>
    );
    expect(screen.getByText('Primary text · Test Author')).toBeTruthy();
    fireEvent.press(screen.getByText('Test Folio'));
    expect(openURL).toHaveBeenCalledWith(url);
    openURL.mockRestore();
  });

  it('should not render a sources section without sources', () => {
    render(
      <SafeAreaProvider initialMetrics={initialMetrics}>
        <TermCard card={mockCard} />
      </SafeAreaProvider>
    );
    expect(screen.queryByText('SOURCES')).toBeNull();
  });

  describe('with several interpretations', () => {
    const cardWithReadings: Term = {
      ...mockCard,
      fullApplication: 'Main detailed application.',
      interpretationLabel: 'Meyer 1570',
      attribution: 'Main attribution',
      interpretations: [
        {
          id: 'older',
          label: 'Liechtenauer',
          attribution: 'Older attribution',
          originalTerm: 'Older Name',
          briefDescription: 'The older reading.',
        },
      ],
    };
    const renderCard = (card: Term) => (
      <SafeAreaProvider initialMetrics={initialMetrics}>
        <TermCard card={card} />
      </SafeAreaProvider>
    );

    it('should switch readings without mixing in text from the main one', () => {
      render(renderCard(cardWithReadings));
      expect(screen.getByText('Main attribution')).toBeTruthy();
      expect(screen.queryByText('The older reading.')).toBeNull();

      fireEvent.press(screen.getByText('Liechtenauer'));
      expect(screen.getByText('The older reading.')).toBeTruthy();
      expect(screen.getByText('Older Name')).toBeTruthy();
      expect(screen.getByText('Older attribution')).toBeTruthy();
      expect(screen.queryByText('Main detailed application.')).toBeNull();

      fireEvent.press(screen.getByText('Meyer 1570'));
      expect(screen.getByText('Main detailed application.')).toBeTruthy();
    });

    it('should go back to the main reading on another card', () => {
      const { rerender } = render(renderCard(cardWithReadings));
      fireEvent.press(screen.getByText('Liechtenauer'));
      rerender(renderCard({ ...cardWithReadings, id: 'other-card' }));
      expect(screen.getByText('Main attribution')).toBeTruthy();
    });

    it('should tell the edit form which reading is being edited', () => {
      render(renderCard(cardWithReadings));
      fireEvent.press(screen.getByText('Liechtenauer'));
      fireEvent.press(screen.getByText(/✏️/));
      expect(useCorrectionModalStore.getState().data).toMatchObject({
        fieldValue: 'The older reading.',
        interpretationId: 'older',
      });
    });
  });
});
