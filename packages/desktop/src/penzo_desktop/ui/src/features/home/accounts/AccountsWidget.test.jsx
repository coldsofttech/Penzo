import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { getBalanceTrend, listAccounts } from '../../../api/accounts/index.js';
import { getLicense } from '../../../api/license/index.js';
import { RevealContext } from '../../../shared/privacy.js';
import { HomeContext } from '../HomeContext.js';
import { ACCOUNTS_DEFAULTS, SIZES } from '../sizes.js';
import AccountsWidget from './AccountsWidget.jsx';

vi.mock('../../../api/accounts/index.js', () => ({
  listAccounts: vi.fn(),
  getBalanceTrend: vi.fn(),
}));
vi.mock('../../../api/license/index.js', () => ({ getLicense: vi.fn() }));
vi.mock('../../../api/profiles/index.js', () => ({ listProfiles: vi.fn() }));

const account = (id, type, balance_minor, more) => ({
  id,
  name: id,
  type,
  currency: 'GBP',
  balance_minor,
  closed_at: null,
  ...more,
});

const show = (settings = {}, { onOpen = vi.fn(), revealed = true, onChange = vi.fn() } = {}) =>
  render(
    <RevealContext value={revealed}>
      <HomeContext value={{ onOpen }}>
        <AccountsWidget
          period="last_30_days"
          settings={{ ...ACCOUNTS_DEFAULTS, ...settings }}
          onChange={onChange}
        />
      </HomeContext>
    </RevealContext>,
  );
const names = () =>
  screen.getAllByRole('listitem').map((row) => row.querySelector('strong').textContent);

beforeEach(() => {
  getLicense.mockResolvedValue({ active: false });
  listAccounts.mockResolvedValue([
    account('Card', 'credit', -25000, { institution: 'Monzo' }),
    account('Everyday', 'current', 100000, { institution: 'Monzo' }),
    account('Purse', 'cash', null),
    account('Old', 'current', 5, { closed_at: '2026-01-01' }),
  ]);
  getBalanceTrend.mockResolvedValue([
    {
      account_id: 'Everyday',
      currency: 'GBP',
      points: [
        { date: '2026-01-01', balance_minor: 90000 },
        { date: '2026-01-05', balance_minor: 100000 },
      ],
    },
  ]);
});

it('lists open accounts with what they hold, and opens one', async () => {
  const onOpen = vi.fn();
  const { container } = show({}, { onOpen });
  expect(await screen.findByText('£1,000.00')).toBeTruthy();
  expect(screen.getByText('Owed')).toBeTruthy();
  expect(screen.getByText('No opening balance')).toBeTruthy();
  expect(names()).toEqual(['Everyday', 'Card', 'Purse']);
  expect((await axe(container)).violations).toEqual([]);
  await userEvent.click(screen.getByRole('button', { name: /Card/ }));
  expect(onOpen).toHaveBeenCalledWith('accounts', { accountId: 'Card' });
});

it('hides amounts, orders by name and leaves out what is unticked', async () => {
  show({ sort: 'name', excluded: ['Purse'] }, { revealed: false });
  expect((await screen.findAllByText('••••')).length).toBe(2);
  expect(names()).toEqual(['Card', 'Everyday']);
});

it('keeps to the Free view without Pro, and says what needs it', async () => {
  show({ trend: true, grouped: true });
  await screen.findByText('Everyday');
  expect(getBalanceTrend).not.toHaveBeenCalled();
  expect(screen.queryByRole('heading', { name: /Monzo/ })).toBeNull();
  await userEvent.click(screen.getByRole('button', { name: 'Account balances settings' }));
  const trend = screen.getByRole('combobox', { name: 'Balance trend' });
  await userEvent.click(trend);
  await userEvent.click(screen.getByRole('option', { name: /Trend over the period.*PRO/ }));
  expect(trend.textContent).toBe('Balances only');
  expect(screen.getByRole('alert').textContent).toBe('Balance trends need Pro.');
});

it('with Pro shows the trend and groups by bank with subtotals', async () => {
  getLicense.mockResolvedValue({ active: true, type: 'pro' });
  show({ trend: true, grouped: true });
  expect(await screen.findByRole('img', { name: /Everyday balance/ })).toBeTruthy();
  expect(screen.getByText('+£100.00')).toBeTruthy();
  expect(screen.getByRole('heading', { name: /Monzo.*£750\.00/ })).toBeTruthy();
});

it('offers every card size and saves the one chosen', async () => {
  const onChange = vi.fn();
  show({}, { onChange });
  await screen.findByText('Everyday');
  await userEvent.click(screen.getByRole('button', { name: 'Account balances settings' }));
  const size = screen.getByRole('combobox', { name: 'Size' });
  await userEvent.click(size);
  expect(
    within(screen.getByRole('listbox'))
      .getAllByRole('option')
      .map((option) => option.textContent),
  ).toEqual(SIZES.map((each) => each.label));
  await userEvent.click(screen.getByRole('option', { name: /Square/ }));
  await userEvent.click(screen.getByRole('button', { name: 'Save' }));
  expect(onChange).toHaveBeenCalledWith(expect.objectContaining({ size: 'square' }));
});
