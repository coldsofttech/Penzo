import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test, vi } from 'vitest';
import { categoriesApi } from '../../api/categories/index.js';
import { getMerchantSpending, getMoney, getSpending } from '../../api/transactions/index.js';
import { RevealContext } from '../../shared/privacy.js';
import ReportingScreen from './ReportingScreen.jsx';

vi.mock('../../api/categories/index.js', () => ({ categoriesApi: { list: vi.fn() } }));
vi.mock('../../api/transactions/index.js', () => ({
  getMerchantSpending: vi.fn(),
  getMoney: vi.fn(),
  getSpending: vi.fn(),
  listTransactions: vi.fn(),
}));

const spent = (category_id, category_name, spent_minor) => ({
  currency: 'GBP',
  category_id,
  category_name,
  spent_minor,
});

test('shows a month, opens a category and switches to a year', async () => {
  categoriesApi.list.mockResolvedValue([]);
  getMoney.mockResolvedValue([
    { currency: 'GBP', key: '', label: '', money_in_minor: 5000, money_out_minor: 2000 },
  ]);
  getSpending.mockImplementation(async ({ category_id }) =>
    category_id ? [spent('s1', 'Groceries', 1500)] : [spent('c1', 'Food', 2000)],
  );
  render(
    <RevealContext value>
      <ReportingScreen admin={false} mainCurrency="GBP" />
    </RevealContext>,
  );
  const table = await screen.findByRole('table', { name: 'Spending by category, GBP' });
  expect(screen.getByText('Left · GBP')).toBeInTheDocument();
  await userEvent.click(within(table).getByRole('button', { name: /Food/ }));
  expect(await within(table).findByText('Groceries')).toBeInTheDocument();

  await userEvent.click(screen.getByRole('button', { name: 'Year' }));
  await screen.findByRole('table');
  const asked = getMoney.mock.lastCall[0];
  expect(asked.date_from).toMatch(/-01-01$/);
  expect(asked.date_to).toMatch(/-12-31$/);
});

test('keeps the calendar and charts for Pro, and offers no Pro ranges', async () => {
  categoriesApi.list.mockResolvedValue([]);
  getMoney.mockResolvedValue([]);
  getSpending.mockResolvedValue([]);
  render(<ReportingScreen admin={false} mainCurrency="GBP" />);

  expect(screen.queryByRole('button', { name: /Day|Week|Custom/ })).not.toBeInTheDocument();

  await userEvent.click(screen.getByRole('button', { name: 'Calendar' }));
  expect(screen.getByRole('alert')).toHaveTextContent('Calendar view');
});

test('groups by merchant and opens one into its categories', async () => {
  categoriesApi.list.mockResolvedValue([]);
  getMoney.mockResolvedValue([
    { currency: 'GBP', key: '', label: '', money_in_minor: 0, money_out_minor: 2000 },
  ]);
  getMerchantSpending.mockResolvedValue([{ currency: 'GBP', merchant: '', spent_minor: 2000 }]);
  getSpending.mockResolvedValue([spent('c1', 'Food', 2000)]);
  render(<ReportingScreen admin={false} mainCurrency="GBP" />);

  await userEvent.click(screen.getByRole('button', { name: 'Merchant' }));
  const table = await screen.findByRole('table', { name: 'Spending by merchant, GBP' });
  await userEvent.click(within(table).getByRole('button', { name: /No merchant/ }));
  expect(await within(table).findByText('Food')).toBeInTheDocument();
  expect(getSpending.mock.lastCall[0].merchant).toBe('');
});
