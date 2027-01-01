import { afterEach, describe, expect, it, vi } from 'vitest';
import { act, renderHook, waitFor } from '@testing-library/react';
import { useNotifications } from './useNotifications.js';
import { mockApi } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

const LIST = 'GET /api/v1/notifications';
const told = (id, more) => ({ id, kind: 'approval', title: id, read: false, ...more });

describe('useNotifications', () => {
  it('announces only what turns up after the first reading', async () => {
    mockApi({ [LIST]: [told('PEN')] });
    const { result } = renderHook(() => useNotifications('me', 0));
    await waitFor(() => expect(result.current.items).toHaveLength(1));
    expect(result.current.arrived).toEqual([]);

    mockApi({ [LIST]: [told('Jar'), told('PEN', { read: true, resolved: true })] });
    act(() => result.current.refresh());
    await waitFor(() => expect(result.current.arrived).toHaveLength(1));
    expect(result.current.unread).toBe(1);
    expect(result.current.items[1].action).toBeUndefined();
  });

  it('marks all as read', async () => {
    const calls = mockApi({ [LIST]: [], 'POST /api/v1/notifications/read': null });
    const { result } = renderHook(() => useNotifications('me', 0));
    await act(() => result.current.readAll());
    expect(calls.map(([request]) => request)).toContain('POST /api/v1/notifications/read');
  });

  it('reads nothing before sign-in', () => {
    const calls = mockApi({});
    renderHook(() => useNotifications(null, 0));
    expect(calls).toEqual([]);
  });
});
