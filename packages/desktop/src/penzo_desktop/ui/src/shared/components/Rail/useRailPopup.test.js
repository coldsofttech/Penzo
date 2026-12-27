import { describe, expect, it } from 'vitest';
import { act, renderHook } from '@testing-library/react';
import useRailPopup from './useRailPopup.js';

const click = { currentTarget: { getBoundingClientRect: () => ({ right: 50, bottom: 10000 }) } };

describe('useRailPopup', () => {
  it('opens beside its control, kept inside the window, and closes again', () => {
    const { result } = renderHook(() => useRailPopup());

    act(() => result.current.toggle(click));
    expect(result.current.place).toEqual({ left: 62, bottom: 8 });

    act(() => result.current.toggle(click));
    expect(result.current.place).toBeNull();
  });
});
