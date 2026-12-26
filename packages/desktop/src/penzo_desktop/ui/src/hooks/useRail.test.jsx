import { StrictMode } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook, waitFor } from '@testing-library/react';
import { getRailExpanded, setRailExpanded } from '../api/core/index.js';
import { useRail } from './useRail.js';

vi.mock('../api/core/index.js', () => ({
  getRailExpanded: vi.fn(),
  setRailExpanded: vi.fn(),
}));

afterEach(() => vi.resetAllMocks());

const hook = () => renderHook(() => useRail('p1'), { wrapper: StrictMode });

describe('useRail', () => {
  it('opens as it was left and saves a change', async () => {
    getRailExpanded.mockResolvedValue(true);
    setRailExpanded.mockResolvedValue(null);
    const { result } = hook();
    await waitFor(() => expect(result.current[0]).toBe(true));

    act(() => result.current[1]());

    expect(result.current[0]).toBe(false);
    expect(setRailExpanded).toHaveBeenCalledWith(false, 'p1');
  });

  it('stays collapsed and still switches when nothing can be read or saved', async () => {
    getRailExpanded.mockRejectedValue(new Error('no'));
    setRailExpanded.mockRejectedValue(new Error('no'));
    const { result } = hook();

    await act(async () => result.current[1]());

    expect(result.current[0]).toBe(true);
  });
});
