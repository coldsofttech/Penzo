import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, expect, it, vi } from 'vitest';
import { setHomeWidgets } from '../../api/core/index.js';
import { getSpending } from '../../api/transactions/index.js';
import { RevealContext } from '../../shared/privacy.js';
import Home from './Home.jsx';
import { toSlices } from './slices.js';

vi.mock('../../api/core/index.js', () => ({
  getHomeWidgets: vi.fn(() => Promise.resolve({})),
  setHomeWidgets: vi.fn(() => Promise.resolve()),
}));
vi.mock('../../api/accounts/index.js', () => ({ listAccounts: () => Promise.resolve([]) }));
vi.mock('../../api/categories/index.js', () => ({
  categoriesApi: { list: () => Promise.resolve([]) },
}));
vi.mock('../../api/transactions/index.js', () => ({
  getSpending: vi.fn(),
  getMoney: () => Promise.resolve([]),
}));
vi.mock('../../api/license/index.js', () => ({
  getLicense: () => Promise.resolve({}),
  getPlanUsage: () => Promise.resolve([]),
}));
vi.mock('../../api/home/index.js', () => ({
  getGettingStarted: () => Promise.resolve({ finished: true, steps: [] }),
}));

const row = (id, spent_minor, currency = 'GBP') => ({
  currency,
  category_id: id,
  category_name: id,
  spent_minor,
});
const show = (revealed, familyName = 'Demo Family') =>
  render(
    <RevealContext value={revealed}>
      <Home profile={{ name: 'Alex' }} familyName={familyName} />
    </RevealContext>,
  );

beforeEach(() => getSpending.mockResolvedValue([row('Food', 7500), row('Home', 2500)]));

it('shows a category\u2019s subcategories, then goes back', async () => {
  show(true);
  const food = await screen.findByRole('button', { name: /Food/ });
  expect(screen.getByText('£100.00')).toBeTruthy();
  getSpending.mockResolvedValue([row('Rent', 7000), row('Food', 500)]);
  await userEvent.click(food);
  expect(getSpending).toHaveBeenLastCalledWith(expect.objectContaining({ category_id: 'Food' }));
  expect(await screen.findByText('No subcategory')).toBeTruthy();
  expect(screen.queryByRole('button', { name: /Rent/ })).toBeNull();
  expect(screen.getByText('Demo Family')).toBeTruthy();
  await userEvent.click(screen.getByRole('button', { name: 'Back' }));
  expect(screen.queryByRole('button', { name: 'Back' })).toBeNull();
});

it('shows the category being pointed at in the middle of the ring', async () => {
  const { container } = show(true);
  await userEvent.hover(await screen.findByRole('button', { name: /Food/ }));
  expect(container.querySelector('.donut p').textContent).toBe('Food£75.0075%');
});

it('hides amounts until details are shown', async () => {
  show(false);
  await screen.findByRole('button', { name: /Food/ });
  expect(screen.queryByText('£75.00')).toBeNull();
});

it('says when there is no spending', async () => {
  getSpending.mockResolvedValue([]);
  show(true);
  expect(await screen.findByText('No spending in this period.')).toBeTruthy();
});

it('keeps five categories and groups the rest for the ring', () => {
  const rows = [60, 50, 40, 30, 20, 10].map((amount) => row(`c${amount}`, amount));
  const { slices, total } = toSlices(rows);
  expect(total).toBe(210);
  expect(slices).toHaveLength(6);
  expect(slices.at(-1)).toMatchObject({ name: 'Everything else', minor: 10, unlisted: true });
});

it('draws each slice so it can wrap round the whole ring', async () => {
  const { container } = show(true);
  await screen.findByRole('button', { name: /Food/ });
  const circles = [...container.querySelectorAll('.donut .slice')];
  expect(circles).toHaveLength(2);
  for (const circle of circles) {
    const [dash, gap] = circle.getAttribute('stroke-dasharray').split(' ').map(Number);
    expect(dash + gap).toBeCloseTo(100);
  }
});

it('lists no more than five categories', async () => {
  getSpending.mockResolvedValue(
    [60, 50, 40, 30, 20, 10].map((amount) => row(`c${amount}`, amount)),
  );
  const { container } = show(true);
  await screen.findByRole('button', { name: /c60/ });
  expect(container.querySelectorAll('.spending-row')).toHaveLength(5);
});

it('saves what the widget menu is set to', async () => {
  const { container } = show(true);
  await userEvent.click(
    await screen.findByRole('button', { name: 'Spending by category settings' }),
  );
  await userEvent.click(screen.getByRole('combobox', { name: 'Size' }));
  await userEvent.click(screen.getByRole('option', { name: /Full width/ }));
  await userEvent.click(screen.getByRole('button', { name: 'Save' }));
  expect(container.querySelector('.widget.size-full')).toBeTruthy();
  await userEvent.click(screen.getByRole('button', { name: 'Spending by category settings' }));
  await userEvent.click(screen.getByRole('button', { name: 'Remove widget' }));
  expect(container.querySelector('.widget[aria-label="Spending by category"]')).toBeNull();
  expect(setHomeWidgets).toHaveBeenLastCalledWith(
    {
      spending: expect.objectContaining({ size: 'full', hidden: true }),
      // The sizes a new page starts with are saved with its first change.
      balance: { size: 'square' },
      money: { size: 'square' },
      notifications: { size: 'square' },
      usage: { hidden: false },
    },
    undefined,
  );
  await userEvent.click(screen.getByRole('button', { name: 'Customise home page' }));
  await userEvent.click(screen.getByRole('combobox', { name: 'Add widget' }));
  await userEvent.click(screen.getByRole('option', { name: 'Spending by category' }));
  expect(container.querySelector('.widget[aria-label="Spending by category"]')).toBeTruthy();
});

it('removes and reorders widgets while customising', async () => {
  const { container } = show(true);
  const places = () =>
    [...container.querySelectorAll('[data-widget]')].map((el) => el.dataset.widget);
  expect(screen.queryByRole('button', { name: 'Remove Total balance' })).toBeNull();
  await userEvent.click(screen.getByRole('button', { name: 'Customise home page' }));
  screen.getByRole('button', { name: 'Move Money in / out with the arrow keys' }).focus();
  await userEvent.keyboard('{ArrowLeft}');
  expect(setHomeWidgets.mock.lastCall[0].money).toEqual({ size: 'square', column: 0 });
  await userEvent.click(screen.getByRole('button', { name: 'Remove Total balance' }));
  expect(places()).not.toContain('balance');
});

it('adds a second money widget, and no third', async () => {
  const { container } = show(true);
  const count = () => container.querySelectorAll('[data-widget^="money"]').length;
  await userEvent.click(screen.getByRole('button', { name: 'Customise home page' }));
  await userEvent.click(screen.getByRole('combobox', { name: 'Add widget' }));
  await userEvent.type(screen.getByRole('searchbox'), 'money');
  await userEvent.click(screen.getByRole('option', { name: 'Money in / Money out' }));
  expect(count()).toBe(2);
  await userEvent.click(screen.getByRole('combobox', { name: 'Add widget' }));
  expect(screen.queryByRole('option', { name: 'Money in / Money out' })).toBeNull();
});
