import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { getLicense } from '../../../api/license/index.js';
import { getMoney } from '../../../api/transactions/index.js';
import { RevealContext } from '../../../shared/privacy.js';
import { MONEY_DEFAULTS } from '../sizes.js';
import MoneyWidget from './MoneyWidget.jsx';

vi.mock('../../../api/transactions/index.js', () => ({ getMoney: vi.fn() }));
vi.mock('../../../api/license/index.js', () => ({ getLicense: vi.fn() }));
vi.mock('../../../api/categories/index.js', () => ({
  categoriesApi: { list: () => Promise.resolve([]) },
}));

const flow = (key, label, money_in_minor, money_out_minor) => ({
  currency: 'GBP',
  key,
  label,
  money_in_minor,
  money_out_minor,
});
const show = (settings = {}, onChange = vi.fn()) =>
  render(
    <RevealContext value={true}>
      <MoneyWidget
        title="Money in / out"
        period="last_30_days"
        settings={{ ...MONEY_DEFAULTS, ...settings }}
        onChange={onChange}
      />
    </RevealContext>,
  );

beforeEach(() => {
  getLicense.mockResolvedValue({ active: false });
  getMoney.mockResolvedValue([flow('a', 'Everyday', 100000, 25000)]);
});

it('shows money in, out and what is left', async () => {
  const { container } = show({ show: 'account' });
  expect(await screen.findByText('£750.00')).toBeTruthy();
  expect(screen.getByText('Everyday')).toBeTruthy();
  expect((await axe(container)).violations).toEqual([]);
});

it('shows only one direction when set to', async () => {
  show({ view: 'out' });
  expect(await screen.findByText('£250.00')).toBeTruthy();
  expect(screen.queryByText('£1,000.00')).toBeNull();
});

it('keeps the Pro breakdowns for Pro', async () => {
  const onChange = vi.fn();
  show({ show: 'merchant' }, onChange);
  await screen.findByText('£750.00');
  expect(getMoney).toHaveBeenLastCalledWith(expect.objectContaining({ by: undefined }));
  await userEvent.click(screen.getByRole('button', { name: 'Money in / out settings' }));
  await userEvent.click(screen.getByRole('combobox', { name: 'Show' }));
  await userEvent.click(screen.getByRole('option', { name: /Top categories/ }));
  expect(screen.getByRole('alert').textContent).toMatch(/need Pro/);
});

it('keeps the monthly trend for Pro', async () => {
  show({ show: 'trend' });
  await screen.findByText('£750.00');
  expect(getMoney).toHaveBeenLastCalledWith(expect.objectContaining({ by: undefined }));
  await userEvent.click(screen.getByRole('button', { name: 'Money in / out settings' }));
  await userEvent.click(screen.getByRole('combobox', { name: 'Show' }));
  await userEvent.click(screen.getByRole('option', { name: /Monthly trend/ }));
  expect(screen.getByRole('alert').textContent).toMatch(/need Pro/);
});

it('asks by month for the trend with Pro', async () => {
  getLicense.mockResolvedValue({ active: true, type: 'pro' });
  getMoney.mockResolvedValue([flow('2026-01', '2026-01', 100000, 25000)]);
  show({ show: 'trend' });
  expect(await screen.findByText('£750.00')).toBeTruthy();
  expect(getMoney).toHaveBeenLastCalledWith(expect.objectContaining({ by: 'month' }));
});

it.each(['square', 'tall', 'wide', 'large', 'full'])(
  'shows the rows at the %s size',
  async (size) => {
    const { container } = show({ size, show: 'account' });
    expect(await screen.findByText('Everyday')).toBeTruthy();
    expect(container.querySelector(`.money-widget.size-${size}`)).toBeTruthy();
  },
);

it('names cash with no bank apart from other accounts with none', async () => {
  getMoney.mockResolvedValue([flow('\0cash', 'Cash', 1000, 849), flow('', '', 500, 0)]);
  const { container } = show({ show: 'institution' });
  expect(await screen.findByText('Cash')).toBeTruthy();
  expect(screen.getByText('No bank or company')).toBeTruthy();
  expect(container.querySelector('.bi-cash-stack')).toBeTruthy();
  expect(container.querySelector('.bi-bank')).toBeTruthy();
});
