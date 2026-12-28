import { renderHook } from '@testing-library/react';
import { expect, it, vi } from 'vitest';
import { targetFilters, useOpenTarget } from './useOpenTarget.js';

const target = { transactionId: 't1', accountId: 'a1', date: '2026-01-05' };

it('opens the transaction asked for once it is listed and can be changed', () => {
  const open = vi.fn();
  const found = { id: 't1', editable: true };
  const { rerender } = renderHook(({ data }) => useOpenTarget(data, target, open), {
    initialProps: { data: null },
  });
  rerender({ data: { items: [found] } });
  rerender({ data: { items: [found] } });
  expect(open.mock.calls).toEqual([[found]]);
  expect(targetFilters(target)).toEqual({
    account_id: 'a1',
    date_from: '2026-01-05',
    date_to: '2026-01-05',
  });
});

it('leaves one that cannot be changed as a row', () => {
  const open = vi.fn();
  renderHook(() => useOpenTarget({ items: [{ id: 't1', editable: false }] }, target, open));
  expect(open).not.toHaveBeenCalled();
});
