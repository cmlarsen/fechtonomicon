import { useCallback, useEffect, useMemo, useRef } from 'react';
import { type AccessibilityActionEvent, StyleSheet, View } from 'react-native';
import { Gesture, GestureDetector } from 'react-native-gesture-handler';
import { WebView, type WebViewMessageEvent } from 'react-native-webview';
import { loadRig } from './data';
import type { FigureCanvasProps } from './FigureCanvas.types';

const ACTIONS = [
  { name: 'increment', label: 'Turn right' },
  { name: 'decrement', label: 'Turn left' },
];

/**
 * iOS and Android: the viewer runs in a WebView, which needs no extra native module.
 * The WebView takes no touches itself. Gestures are read here, so that a finger moving up or down still scrolls
 * the card and one moving sideways turns the figure.
 */
export function FigureCanvas({ scene, resetCount, label, onMoved, onFail }: FigureCanvasProps) {
  const web = useRef<WebView>(null);
  const loaded = useRef(false);
  const latest = useRef({ scene, onMoved, onFail });
  latest.current = { scene, onMoved, onFail };

  const call = useCallback((method: string, ...args: unknown[]) => {
    const list = args.map((a) => JSON.stringify(a)).join(',');
    web.current?.injectJavaScript(`window.figure&&window.figure.${method}(${list});true;`);
  }, []);

  const handleMessage = useCallback(
    ({ nativeEvent }: WebViewMessageEvent) => {
      const { data } = nativeEvent;
      if (data === 'ready') {
        loadRig()
          .then((rig) => {
            call('load', rig);
            loaded.current = true;
            if (latest.current.scene) call('show', latest.current.scene);
          })
          .catch(() => latest.current.onFail());
      } else if (data === 'failed') {
        latest.current.onFail();
      } else {
        latest.current.onMoved(data === 'moved');
      }
    },
    [call]
  );

  // The system can end a WebView's process in the background. Loading it again sends 'ready' once more.
  const handleGone = useCallback(() => {
    loaded.current = false;
    web.current?.reload();
  }, []);

  useEffect(() => {
    if (scene && loaded.current) call('show', scene);
  }, [scene, call]);

  useEffect(() => {
    if (resetCount) call('reset');
  }, [resetCount, call]);

  const gesture = useMemo(() => {
    const turn = Gesture.Pan()
      .runOnJS(true)
      .maxPointers(1)
      .activeOffsetX([-8, 8])
      .failOffsetY([-12, 12])
      .onChange((e) => call('turn', e.changeX, e.changeY));
    const slide = Gesture.Pan()
      .runOnJS(true)
      .minPointers(2)
      .onChange((e) => call('slide', e.changeX, e.changeY));
    const pinch = Gesture.Pinch()
      .runOnJS(true)
      .onChange((e) => call('zoom', e.scaleChange));
    return Gesture.Simultaneous(turn, slide, pinch);
  }, [call]);

  const handleAction = useCallback(
    ({ nativeEvent }: AccessibilityActionEvent) =>
      call('turn', nativeEvent.actionName === 'increment' ? 40 : -40, 0),
    [call]
  );

  return (
    <GestureDetector gesture={gesture}>
      <View
        style={styles.fill}
        collapsable={false}
        accessible
        accessibilityRole="adjustable"
        accessibilityLabel={label}
        accessibilityActions={ACTIONS}
        onAccessibilityAction={handleAction}
      >
        <View style={styles.fill} pointerEvents="none">
          <WebView
            ref={web}
            source={source}
            originWhitelist={['*']}
            style={styles.web}
            scrollEnabled={false}
            onMessage={handleMessage}
            onContentProcessDidTerminate={handleGone}
            onRenderProcessGone={handleGone}
            onError={onFail}
          />
        </View>
      </View>
    </GestureDetector>
  );
}

const source = { html: require('../../assets/figure/viewer.json').html as string };

const styles = StyleSheet.create({
  fill: {
    flex: 1,
  },
  web: {
    flex: 1,
    backgroundColor: 'transparent',
  },
});
