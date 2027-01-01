import { StrictMode } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook, waitFor } from '@testing-library/react';
import { getAccountsView, setAccountsView } from '../api/core/index.js';
import { useAccountsView } from './useAccountsView.js';

vi.mock('../api/core/index.js', () => ({
  getAccountsView: vi.fn(),
  setAccountsView: vi.fn(),
}));

afterEach(() => vi.resetAllMocks());

describe('useAccountsView', () => {
  it('reads the saved view and saves a change', async () => {
    getAccountsView.mockResolvedValue('rows');
    setAccountsView.mockResolvedValue(null);
    const { result } = renderHook(() => useAccountsView('p1'), { wrapper: StrictMode });
    await waitFor(() => expect(result.current[0]).toBe('rows'));

    act(() => result.current[1]('cards'));

    expect(result.current[0]).toBe('cards');
    expect(setAccountsView).toHaveBeenCalledWith('cards', 'p1');
    expect(getAccountsView).toHaveBeenCalledWith('p1');
  });
});
