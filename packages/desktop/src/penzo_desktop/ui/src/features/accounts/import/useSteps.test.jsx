import { act, renderHook } from '@testing-library/react';
import { expect, test, vi } from 'vitest';
import { useSteps } from './useSteps.js';

test.each([
  ['saved', 2, true],
  ['profile', 1, false],
  ['detected', 1, false],
])('a %s layout opens step %i', async (layout, step, applied) => {
  const flow = { staged: null, rows: [], stale: true, read: vi.fn(async () => ({ layout })) };
  const { result } = renderHook(() => useSteps(flow, vi.fn()));
  await act(() => result.current.readFile());
  expect(result.current.current).toBe(step);
  expect(result.current.applied).toBe(applied);
});
