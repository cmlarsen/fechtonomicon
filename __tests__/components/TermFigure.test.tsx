import { act, fireEvent, render, screen, waitFor } from '@testing-library/react-native';
import { TermFigure } from '../../src/components/TermFigure';
import type { FigureCanvasProps } from '../../src/figure/FigureCanvas.types';
import type { Term } from '../../src/types/term';

let canvas: FigureCanvasProps | undefined;
jest.mock('../../src/figure/FigureCanvas', () => ({
  FigureCanvas: (props: FigureCanvasProps) => {
    canvas = props;
    return null;
  },
}));
jest.mock('../../src/figure/data', () => ({
  loadPose: jest.fn((id: string) => Promise.resolve({ figures: [], id })),
}));

const card = (id: string): Term => ({
  id,
  category: 'guard',
  weapon: 'longsword',
  originalTerm: id,
  englishTerm: id,
  briefDescription: '',
});
const shows = (id: string) =>
  waitFor(() => expect(canvas?.scene).toEqual({ pose: { figures: [], id } }));

describe('TermFigure', () => {
  beforeEach(() => {
    canvas = undefined;
  });

  it('draws nothing for a card without a figure', () => {
    render(<TermFigure card={card('italian.long.punta')} />);
    expect(canvas).toBeUndefined();
    expect(screen.queryByTestId('term-figure')).toBeNull();
  });

  it('shows the pose, and offers a reset only once the view has moved', async () => {
    render(<TermFigure card={card('meyer1570.long.ochs')} />);
    await shows('Ochs');
    expect(screen.queryByText('Reset view')).toBeNull();
    act(() => canvas?.onMoved(true));
    fireEvent.press(screen.getByText('Reset view'));
    expect(canvas?.resetCount).toBe(1);
  });

  it('switches between the pictures of one card and starts over on the next', async () => {
    const { rerender } = render(<TermFigure card={card('meyer1570.long.prellhau')} />);
    await shows('MA_PrellhauwSingle');
    fireEvent.press(screen.getByText('Double'));
    await shows('MA_PrellhauwDouble');
    rerender(<TermFigure card={card('meyer1570.long.zwerchhau')} />);
    await shows('MA_Zwerch');
  });

  it('steps aside when 3D is not available', async () => {
    render(<TermFigure card={card('meyer1570.long.kreuz')} />);
    await waitFor(() => expect(canvas?.scene).toEqual({ sword: 'cross' }));
    act(() => canvas?.onFail());
    expect(screen.queryByTestId('term-figure')).toBeNull();
  });
});
