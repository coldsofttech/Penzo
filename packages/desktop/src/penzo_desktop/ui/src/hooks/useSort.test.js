import { describe, expect, it } from 'vitest';
import { act, renderHook } from '@testing-library/react';
import { useSort } from './useSort.js';

describe('useSort', () => {
  it('reverses a column picked again and starts another ascending', () => {
    const { result } = renderHook(() => useSort('name'));
    act(() => result.current[1]('name'));
    expect(result.current[0]).toEqual({ column: 'name', descending: true });
    act(() => result.current[1]('type'));
    expect(result.current[0]).toEqual({ column: 'type', descending: false });
  });
});
