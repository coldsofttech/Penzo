import { describe, expect, it } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import { useLoaded } from './useLoaded.js';

const found = () => Promise.resolve(['a']);
const failed = () => Promise.reject(new Error('Offline'));

describe('useLoaded', () => {
  it('answers with what was loaded', async () => {
    const { result } = renderHook(() => useLoaded(found, []));
    await waitFor(() => expect(result.current.value).toEqual(['a']));
  });

  it('gives the reason it failed', async () => {
    const { result } = renderHook(() => useLoaded(failed, []));
    await waitFor(() => expect(result.current.error).toBe('Offline'));
  });
});
