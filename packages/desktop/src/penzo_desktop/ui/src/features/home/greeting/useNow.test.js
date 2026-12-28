import { act, renderHook } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import { useNow } from './useNow.js';

afterEach(() => vi.useRealTimers());

it('moves on each minute and stops when unmounted', () => {
  vi.useFakeTimers({ now: new Date(2026, 5, 10, 11, 59) });
  const { result, unmount } = renderHook(() => useNow());
  act(() => vi.advanceTimersByTime(60_000));
  expect(result.current.getHours()).toBe(12);
  unmount();
  expect(vi.getTimerCount()).toBe(0);
});
