import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { axe } from 'vitest-axe';
import AccountFilters from './AccountFilters.jsx';
import { filterAccounts, filterChoices, NO_FILTERS, usableFilters } from './filters.js';

const ACCOUNTS = [
  { name: 'Main', institution: 'Acme', type: 'current', currency: 'GBP', country: 'GB' },
  {
    name: 'Old pot',
    institution: null,
    type: 'cash',
    currency: 'INR',
    country: 'IN',
    closed_at: '2026-01-01',
  },
];

const names = (filters) =>
  filterAccounts(ACCOUNTS, { ...NO_FILTERS, ...filters }).map((account) => account.name);

describe('account filters', () => {
  it('narrows by search, dropdowns and status together', () => {
    expect(names({})).toEqual(['Main', 'Old pot']);
    expect(names({ search: ' acm ' })).toEqual(['Main']);
    expect(names({ status: 'closed', currency: 'INR' })).toEqual(['Old pot']);
    expect(names({ status: 'open', type: 'cash' })).toEqual([]);
  });

  it('drops a choice that no account has', () => {
    const filters = { ...NO_FILTERS, institution: 'Gone', currency: 'GBP' };
    expect(usableFilters(filters, filterChoices(ACCOUNTS))).toMatchObject({
      institution: '',
      currency: 'GBP',
    });
  });

  it('reports a change and is accessible', async () => {
    const onChange = vi.fn();
    const { container } = render(
      <AccountFilters filters={NO_FILTERS} choices={filterChoices(ACCOUNTS)} onChange={onChange} />,
    );
    await userEvent.click(screen.getByRole('button', { name: 'Filters' }));
    await userEvent.click(screen.getByRole('button', { name: 'Status' }));
    await userEvent.click(screen.getByRole('radio', { name: 'Closed' }));
    expect(onChange).toHaveBeenCalledWith({ ...NO_FILTERS, status: 'closed' });
    expect(await axe(container)).toHaveNoViolations();
  });
});
