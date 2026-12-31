import { describe, expect, it } from 'vitest';
import { act, renderHook } from '@testing-library/react';
import { useViewHistory } from './useViewHistory.js';

describe('useViewHistory', () => {
  it('moves back and forward, dropping what was ahead on a new page', () => {
    const { result } = renderHook(() => useViewHistory(), { reactStrictMode: true });
    act(() => result.current.open('accounts', { accountId: 'a1' }));
    act(() => result.current.open('plans'));
    act(() => result.current.step(-1));
    expect(result.current.view).toBe('accounts');
    expect(result.current.target).toEqual({ accountId: 'a1' });
    act(() => result.current.step(1));
    expect(result.current.view).toBe('plans');
    act(() => result.current.step(-2));
    act(() => result.current.open('reporting'));
    act(() => result.current.step(1));
    expect(result.current.view).toBe('reporting');
    act(() => result.current.reset());
    expect(result.current.view).toBe('home');
  });
});
