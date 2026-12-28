import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { beforeEach, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { getMoney, getSpending } from '../../api/transactions/index.js';
import { show } from '../../shared/components/DateField/dates.js';
import { RevealContext } from '../../shared/privacy.js';
import { periodFilters } from '../transactions/periods.js';
import Home from './Home.jsx';

vi.mock('../../api/core/index.js', () => ({
  getHomeWidgets: () => Promise.resolve({}),
  setHomeWidgets: () => Promise.resolve(),
}));
vi.mock('../../api/accounts/index.js', () => ({ listAccounts: () => Promise.resolve([]) }));
vi.mock('../../api/categories/index.js', () => ({
  categoriesApi: { list: () => Promise.resolve([]) },
}));
vi.mock('../../api/transactions/index.js', () => ({
  getSpending: vi.fn(() => Promise.resolve([])),
  getMoney: vi.fn(() => Promise.resolve([])),
}));
vi.mock('../../api/license/index.js', () => ({
  getLicense: () => Promise.resolve({}),
  getPlanUsage: () => Promise.resolve([]),
}));
vi.mock('../../api/home/index.js', () => ({
  getGettingStarted: () => Promise.resolve({ finished: true, steps: [] }),
}));

const month = periodFilters('last_30_days');
const range = (date_from, date_to) => expect.objectContaining({ date_from, date_to });

async function choose() {
  const view = render(
    <RevealContext value>
      <Home profile={{ name: 'Alex' }} familyName="Demo Family" />
    </RevealContext>,
  );
  await userEvent.selectOptions(screen.getByLabelText('Period'), 'custom');
  return view;
}

const enter = async (label, text) => {
  await userEvent.clear(screen.getByLabelText(label));
  await userEvent.type(screen.getByLabelText(label), text);
};

beforeEach(() => {
  getSpending.mockClear();
  getMoney.mockClear();
});

it('starts from the range on show, and names it on the widgets', async () => {
  const { container } = await choose();
  expect(screen.getByLabelText('From').value).toBe(show(month.date_from));
  expect(screen.getByLabelText('To').value).toBe(show(month.date_to));
  const named = `${show(month.date_from)} – ${show(month.date_to)}`;
  expect(await screen.findAllByText(named)).toHaveLength(2);
  expect((await axe(container)).violations).toEqual([]);
});

it('asks every widget for the chosen dates', async () => {
  await choose();
  await enter('From', '15/03/2024');
  await enter('To', '20/05/2024');
  const chosen = range('2024-03-15', '2024-05-20');
  expect(getSpending).toHaveBeenLastCalledWith(chosen);
  expect(getMoney).toHaveBeenLastCalledWith(chosen);
  expect(await screen.findAllByText('15/03/2024 – 20/05/2024')).toHaveLength(2);
});

it('asks for nothing while a date is missing or out of order', async () => {
  await choose();
  getSpending.mockClear();
  getMoney.mockClear();
  await userEvent.clear(screen.getByLabelText('From'));
  expect(screen.getByRole('status').textContent).toMatch(/both dates/);
  await enter('To', '31/02/2024');
  await enter('To', '01/01/2024');
  await enter('From', '02/01/2024');
  expect(screen.getByLabelText('From').value).toBe('02/01/2024');
  expect(getSpending).not.toHaveBeenCalled();
  expect(getMoney).not.toHaveBeenCalled();
});

it('offers no From date after the To date', async () => {
  await choose();
  await enter('From', '05/01/2024');
  await enter('To', '10/01/2024');
  await userEvent.click(screen.getAllByRole('button', { name: 'Open calendar' })[0]);
  expect(screen.getByRole('button', { name: '10 January 2024' })).toBeEnabled();
  expect(screen.getByRole('button', { name: '11 January 2024' })).toBeDisabled();
});

it('takes a To date typed first once From allows it', async () => {
  await choose();
  await enter('To', '20/05/2024');
  await enter('From', '15/03/2024');
  expect(screen.getByLabelText('To').value).toBe('20/05/2024');
  expect(getMoney).toHaveBeenLastCalledWith(range('2024-03-15', '2024-05-20'));
});
