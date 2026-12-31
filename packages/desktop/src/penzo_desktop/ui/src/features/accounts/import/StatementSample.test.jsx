import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, expect, test, vi } from 'vitest';
import { UpgradeContext } from '../../../shared/upgrade.js';
import StatementSample from './StatementSample.jsx';

vi.mock('../../../shared/components/AddonSlot/AddonSlot.jsx', () => ({
  default: ({ fallback }) => fallback,
}));

afterEach(cleanup);

const show = (admin, open = vi.fn()) => {
  render(
    <UpgradeContext.Provider value={{ admin, open }}>
      <StatementSample file={{ content: 'aGk=' }} password="" />
    </UpgradeContext.Provider>,
  );
  return open;
};

test('leads an admin without Pro to it', () => {
  const open = show(true);
  fireEvent.click(screen.getByRole('button', { name: /^Send a masked sample to support/ }));
  expect(open).toHaveBeenCalled();
});

test('only says it is there to anyone else', () => {
  show(false);
  expect(screen.queryByRole('button')).toBeNull();
  expect(screen.getByText(/A masked sample can be sent to support/)).toBeTruthy();
});
