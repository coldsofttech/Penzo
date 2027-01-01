import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { listAccounts } from '../../../api/accounts/index.js';
import { listTransactions } from '../../../api/transactions/index.js';
import { RevealContext } from '../../../shared/privacy.js';
import { HomeContext } from '../HomeContext.js';
import { RECENT_DEFAULTS, SIZES } from '../sizes.js';
import RecentWidget from './RecentWidget.jsx';

vi.mock('../../../api/accounts/index.js', () => ({ listAccounts: vi.fn() }));
vi.mock('../../../api/categories/index.js', () => ({
  categoriesApi: { list: vi.fn().mockResolvedValue([]) },
}));
vi.mock('../../../api/transactions/index.js', () => ({ listTransactions: vi.fn() }));
vi.mock('../../../api/profiles/index.js', () => ({ listProfiles: vi.fn() }));

const onOpen = vi.fn();
const onChange = vi.fn();
const show = (settings = {}) =>
  render(
    <RevealContext value={true}>
      <HomeContext value={{ onOpen }}>
        <RecentWidget settings={{ ...RECENT_DEFAULTS, ...settings }} onChange={onChange} />
      </HomeContext>
    </RevealContext>,
  );

beforeEach(() => {
  listAccounts.mockResolvedValue([{ id: 'a1', name: 'Everyday', closed_at: null }]);
  listTransactions.mockResolvedValue({
    items: [
      {
        id: 't1',
        date: '2026-01-05',
        merchant: 'Tesco',
        category_name: 'Food',
        amount_minor: -1234,
        currency: 'GBP',
      },
    ],
  });
});

it('lists the latest of the account chosen and opens Transactions', async () => {
  const { container } = show({ account: 'a1', count: 10 });
  expect(await screen.findByText('Tesco')).toBeTruthy();
  expect(screen.getByText('· Food').parentElement.textContent).toBe('05/01/2026 · Food');
  expect(screen.getByText('-£12.34')).toBeTruthy();
  expect(listTransactions).toHaveBeenCalledWith(
    expect.objectContaining({ page_size: 10, account_id: 'a1', everyone: undefined }),
  );
  expect((await axe(container)).violations).toEqual([]);
  await userEvent.click(screen.getByRole('button', { name: /Tesco/ }));
  expect(onOpen).toHaveBeenCalledWith('transactions');
});

it('saves how many to list', async () => {
  show();
  await screen.findByText('Tesco');
  await userEvent.click(screen.getByRole('button', { name: 'Recent transactions settings' }));
  await userEvent.click(screen.getByRole('button', { name: '10' }));
  await userEvent.click(screen.getByRole('button', { name: 'Save' }));
  expect(onChange).toHaveBeenCalledWith(expect.objectContaining({ count: 10 }));
});

it('offers every card size and saves the one chosen', async () => {
  show();
  await screen.findByText('Tesco');
  await userEvent.click(screen.getByRole('button', { name: 'Recent transactions settings' }));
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
