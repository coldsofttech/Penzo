import { describe, expect, it, vi } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import { getMoneyColours } from '../api/core/index.js';
import { useMoneyColours } from './useMoneyColours.js';

vi.mock('../api/core/index.js');

const applied = (kind) => document.documentElement.style.getPropertyValue(`--money-${kind}`);

describe('useMoneyColours', () => {
  it('applies the saved colours to the page', async () => {
    getMoneyColours.mockResolvedValue({ in: 'blue', out: 'red', transfer: 'purple' });
    renderHook(() => useMoneyColours('p1'));

    expect(applied('out')).toBe('var(--swatch-grey)');
    await waitFor(() => expect(applied('out')).toBe('var(--swatch-red)'));
  });

  it('keeps the defaults when what was saved is not usable', async () => {
    getMoneyColours.mockResolvedValue({ in: 'url(x)' });
    const { result } = renderHook(() => useMoneyColours('p1'));

    await waitFor(() => expect(getMoneyColours).toHaveBeenCalled());
    expect(result.current[0]).toEqual({ in: 'green', out: 'grey', transfer: 'blue' });
  });
});
