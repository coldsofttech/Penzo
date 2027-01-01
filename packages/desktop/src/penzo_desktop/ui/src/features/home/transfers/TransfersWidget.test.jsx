import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { getLicense } from '../../../api/license/index.js';
import { getTransfers } from '../../../api/transactions/index.js';
import { RevealContext } from '../../../shared/privacy.js';
import { HomeContext } from '../HomeContext.js';
import { SIZES, TRANSFERS_DEFAULTS } from '../sizes.js';
import TransfersWidget from './TransfersWidget.jsx';

vi.mock('../../../api/license/index.js', () => ({ getLicense: vi.fn() }));
vi.mock('../../../api/transactions/index.js', () => ({ getTransfers: vi.fn() }));

const pair = {
  from_account_id: 'a1',
  from_account_name: 'Everyday',
  to_account_id: 'a2',
  to_account_name: 'Savings',
  currency: 'GBP',
};
const onOpen = vi.fn();
const show = (settings = {}, onChange = vi.fn()) =>
  render(
    <RevealContext value={true}>
      <HomeContext value={{ onOpen }}>
        <TransfersWidget
          period="last_30_days"
          settings={{ ...TRANSFERS_DEFAULTS, ...settings }}
          onChange={onChange}
        />
      </HomeContext>
    </RevealContext>,
  );

beforeEach(() => {
  getLicense.mockResolvedValue({ active: false });
  getTransfers.mockResolvedValue({
    items: [{ ...pair, id: 't1', date: '2026-01-05', amount_minor: 1000 }],
    totals: [{ currency: 'GBP', amount_minor: 2500 }],
    routes: [{ ...pair, amount_minor: 2500, count: 2 }],
  });
});

it('shows the total and latest, and opens a transaction', async () => {
  const { container } = show({ routes: true });
  expect(await screen.findByText('£25.00')).toBeTruthy();
  expect(screen.queryByRole('list', { name: 'By route' })).toBeNull();
  expect(getTransfers).toHaveBeenLastCalledWith(expect.objectContaining({ by: undefined }));
  expect((await axe(container)).violations).toEqual([]);
  await userEvent.click(screen.getByRole('button', { name: /Everyday → Savings/ }));
  expect(onOpen).toHaveBeenCalledWith('transactions', {
    transactionId: 't1',
    accountId: 'a1',
    date: '2026-01-05',
    everyone: undefined,
  });
});

it('with Pro adds the totals by route', async () => {
  getLicense.mockResolvedValue({ active: true, type: 'pro' });
  show({ routes: true });
  expect(await screen.findByRole('list', { name: 'By route' })).toBeTruthy();
  expect(screen.getByText('2 transfers')).toBeTruthy();
});

it('marks the route summary as Pro in its own row, and refuses it', async () => {
  show();
  await screen.findByText('£25.00');
  await userEvent.click(screen.getByRole('button', { name: 'Transfers settings' }));
  const shows = screen.getByRole('combobox', { name: 'Show' });
  await userEvent.click(shows);
  await userEvent.click(screen.getByRole('option', { name: /Summary by route.*PRO/ }));
  expect(shows.textContent).toBe('Latest transfers');
  expect(screen.getByRole('alert').textContent).toBe('The summary by route needs Pro.');
});

it('offers every card size and saves the one chosen', async () => {
  const onChange = vi.fn();
  show({}, onChange);
  await screen.findByText('£25.00');
  await userEvent.click(screen.getByRole('button', { name: 'Transfers settings' }));
  const size = screen.getByRole('combobox', { name: 'Size' });
  await userEvent.click(size);
  expect(
    within(screen.getByRole('listbox'))
      .getAllByRole('option')
      .map((option) => option.textContent),
  ).toEqual(SIZES.map((each) => each.label));
  await userEvent.click(screen.getByRole('option', { name: /Large/ }));
  await userEvent.click(screen.getByRole('button', { name: 'Save' }));
  expect(onChange).toHaveBeenCalledWith(expect.objectContaining({ size: 'large' }));
});
