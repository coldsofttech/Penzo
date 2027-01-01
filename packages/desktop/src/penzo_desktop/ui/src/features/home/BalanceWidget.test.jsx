import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { listAccounts } from '../../api/accounts/index.js';
import { RevealContext } from '../../shared/privacy.js';
import BalanceWidget from './BalanceWidget.jsx';
import { BALANCE_DEFAULTS } from './sizes.js';

vi.mock('../../api/accounts/index.js', () => ({ listAccounts: vi.fn() }));

const account = (id, type, balance_minor, currency = 'GBP') => ({
  id,
  name: id,
  type,
  currency,
  balance_minor,
  closed_at: null,
});
const show = (settings = {}, onChange = vi.fn()) =>
  render(
    <RevealContext value={true}>
      <BalanceWidget settings={{ ...BALANCE_DEFAULTS, ...settings }} onChange={onChange} />
    </RevealContext>,
  );

beforeEach(() =>
  listAccounts.mockResolvedValue([
    account('Everyday', 'current', 100000),
    account('Card', 'credit', -25000),
    account('Dollars', 'savings', 5000, 'USD'),
    account('Unknown', 'cash', null),
  ]),
);

it('totals each currency and opens a type', async () => {
  const { container } = show();
  expect(await screen.findByText('£750.00')).toBeTruthy();
  expect(screen.getAllByText('$50.00')).toHaveLength(2);
  expect(screen.getByText(/no opening balance: 1/)).toBeTruthy();
  expect((await axe(container)).violations).toEqual([]);
  await userEvent.click(screen.getByRole('button', { name: /Credit card/ }));
  expect(screen.getByText('Card')).toBeTruthy();
  expect(screen.queryByText('Everyday')).toBeNull();
  await userEvent.click(screen.getByRole('button', { name: 'Back' }));
  expect(screen.getByRole('button', { name: /Credit card/ })).toBeTruthy();
});

it('shows only the total when asked', async () => {
  show({ show: 'total', currency: 'GBP' });
  expect(await screen.findByText('£750.00')).toBeTruthy();
  expect(screen.queryByRole('list')).toBeNull();
});

it('leaves out the accounts the settings untick', async () => {
  const onChange = vi.fn();
  show({ show: 'top3' }, onChange);
  await screen.findByText('Everyday');
  await userEvent.click(screen.getByRole('button', { name: 'Total balance settings' }));
  await userEvent.click(await screen.findByRole('combobox', { name: 'Which accounts' }));
  await userEvent.click(screen.getByRole('option', { name: /Card/ }));
  await userEvent.click(screen.getByRole('button', { name: 'Save' }));
  expect(onChange).toHaveBeenCalledWith(expect.objectContaining({ excluded: ['Card'] }));
});

it('lists the accounts of whose are picked before saving', async () => {
  listAccounts.mockImplementation((everyone) =>
    Promise.resolve([account(everyone ? 'Theirs' : 'Mine only', 'current', 100)]),
  );
  render(<BalanceWidget settings={BALANCE_DEFAULTS} admin onChange={vi.fn()} />);
  await userEvent.click(screen.getByRole('button', { name: 'Total balance settings' }));
  await userEvent.click(await screen.findByRole('combobox', { name: 'Which accounts' }));
  expect(await screen.findByRole('option', { name: /Mine only/ })).toBeTruthy();
  await userEvent.click(screen.getByRole('button', { name: 'Family' }));
  await userEvent.click(await screen.findByRole('combobox', { name: 'Which accounts' }));
  expect(await screen.findByRole('option', { name: /Theirs/ })).toBeTruthy();
  expect(screen.queryByRole('option', { name: /Mine only/ })).toBeNull();
});

it('totals by bank or company and opens one', async () => {
  listAccounts.mockResolvedValue([
    { ...account('Everyday', 'current', 100000), institution: 'Monzo' },
    { ...account('Pot', 'savings', 5000), institution: 'Monzo' },
    account('Wallet', 'cash', 200),
    account('Loose', 'current', 300),
  ]);
  show({ show: 'bank' });
  await userEvent.click(await screen.findByRole('button', { name: /Monzo/ }));
  expect(screen.getByText('Pot')).toBeTruthy();
  expect(screen.queryByText('Wallet')).toBeNull();
  await userEvent.click(screen.getByRole('button', { name: 'Back' }));
  expect(screen.getByRole('button', { name: /No bank or company/ })).toBeTruthy();
  await userEvent.click(screen.getByRole('button', { name: /^Cash/ }));
  expect(screen.getByText('Wallet')).toBeTruthy();
  expect(screen.queryByText('Loose')).toBeNull();
});
