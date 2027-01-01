import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { getSpending } from '../../api/transactions/index.js';
import { RevealContext } from '../../shared/privacy.js';
import { SPENDING_DEFAULTS } from './sizes.js';
import { HomeContext } from './HomeContext.js';
import SpendingWidget from './SpendingWidget.jsx';

vi.mock('../../api/categories/index.js', () => ({
  categoriesApi: { list: () => Promise.resolve([]) },
}));
vi.mock('../../api/transactions/index.js', () => ({ getSpending: vi.fn() }));

const row = (id, spent_minor) => ({
  currency: 'GBP',
  category_id: id,
  category_name: id,
  spent_minor,
});
const show = (settings = {}, onChange = vi.fn()) =>
  render(
    <RevealContext value={true}>
      <SpendingWidget
        period="last_30_days"
        settings={{ ...SPENDING_DEFAULTS, ...settings }}
        onChange={onChange}
      />
    </RevealContext>,
  );

beforeEach(() => getSpending.mockResolvedValue([row('Food', 7500), row('Home', 2500)]));

it('shows the chart and the details unless told otherwise', async () => {
  const { container } = show();
  expect(await screen.findByRole('button', { name: /Food/ })).toBeTruthy();
  expect(container.querySelector('.donut')).toBeTruthy();
});

it('shows only the details', async () => {
  const { container } = show({ parts: 'details' });
  expect(await screen.findByRole('button', { name: /Food/ })).toBeTruthy();
  expect(container.querySelector('.donut')).toBeNull();
});

it('opens a category from a chart shown alone, by keyboard', async () => {
  const { container } = show({ parts: 'chart' });
  const slice = await screen.findByRole('button', {
    name: 'Food, £75.00, 75%: show subcategories',
  });
  expect(container.querySelector('.spending-list')).toBeNull();
  expect((await axe(container)).violations).toEqual([]);
  slice.focus();
  await userEvent.keyboard('{Enter}');
  expect(getSpending).toHaveBeenLastCalledWith(expect.objectContaining({ category_id: 'Food' }));
  expect(await screen.findByRole('img', { name: 'Home, £25.00, 25%' })).toBeTruthy();
  await userEvent.click(screen.getByRole('button', { name: /back/i }));
  expect(await screen.findByRole('button', { name: /Food, £75.00/ })).toBeTruthy();
});

it('saves the choice', async () => {
  const onChange = vi.fn();
  show({}, onChange);
  await userEvent.click(screen.getByRole('button', { name: 'Spending by category settings' }));
  await userEvent.click(screen.getByRole('button', { name: 'Chart' }));
  await userEvent.click(screen.getByRole('button', { name: 'Save' }));
  expect(onChange).toHaveBeenCalledWith(expect.objectContaining({ parts: 'chart' }));
});

it.each([
  ['the main currency', {}, 'INR', '\u20b93.00'],
  ['the chosen currency', { currency: 'GBP' }, 'INR', '\u00a375.00'],
  ['the first currency without the main one', {}, 'USD', '\u00a375.00'],
])('shows %s', async (_, settings, mainCurrency, amount) => {
  getSpending.mockResolvedValue([row('Food', 7500), { ...row('Rent', 300), currency: 'INR' }]);
  render(
    <HomeContext value={{ mainCurrency }}>
      <RevealContext value={true}>
        <SpendingWidget
          period="last_30_days"
          settings={{ ...SPENDING_DEFAULTS, ...settings }}
          onChange={vi.fn()}
        />
      </RevealContext>
    </HomeContext>,
  );
  expect((await screen.findAllByText(amount, { exact: false })).length).toBeGreaterThan(0);
});
