import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, it, vi } from 'vitest';
import { UpgradeContext } from '../../../shared/upgrade.js';
import UsageWidget from './UsageWidget.jsx';

vi.mock('../../../api/license/index.js', () => ({
  getPlanUsage: () =>
    Promise.resolve([
      { key: 'merchants', used: 5, limit: 5 },
      { key: 'categories', used: 1, limit: 5 },
      { key: 'families', used: 1, limit: null },
    ]),
}));

const show = (admin, open = () => {}) =>
  render(
    <UpgradeContext value={{ admin, open }}>
      <UsageWidget settings={{ size: 'tall' }} onChange={() => {}} />
    </UpgradeContext>,
  );

it('shows each limit with a bar and opens the plans', async () => {
  const open = vi.fn();
  const { container } = show(true, open);
  expect(await screen.findByText('5 of 5')).toBeTruthy();
  expect(screen.getByText('1 of 5')).toBeTruthy();
  expect(screen.getByText('1 · No limit')).toBeTruthy();
  expect(screen.getAllByRole('meter')).toHaveLength(3);
  expect(container.querySelectorAll('.usage-row.full')).toHaveLength(1);
  await userEvent.click(screen.getByRole('button', { name: /Plans & features/ }));
  expect(open).toHaveBeenCalled();
});

it('offers the plans page only to the admin, who alone can open it', async () => {
  show(false);
  await screen.findByText('5 of 5');
  expect(screen.queryByRole('button', { name: /Plans & features/ })).toBeNull();
});
