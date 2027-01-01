import { afterEach, describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import CategoriesScreen from './CategoriesScreen.jsx';
import MerchantsScreen from './MerchantsScreen.jsx';
import { mockApi } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

const category = (id, name, more) => ({
  id,
  name,
  type: 'spend',
  parent_id: null,
  system: false,
  custom: true,
  shared: true,
  ...more,
});
const click = async (name) => userEvent.click(await screen.findByRole('button', { name }));
const show = (isAdmin = true, view = 'rows', more = [], Screen = CategoriesScreen) => {
  const calls = mockApi({
    'GET /api/v1/categories/plan': { custom_limit: null, subcategory_limit: null },
    'GET /api/v1/merchants/plan': { custom_limit: null },
    'GET /api/v1/categories': [
      category('1', 'Groceries'),
      category('2', 'Supermarket', { parent_id: '1' }),
      category('3', 'Transfers', { system: true, custom: false }),
      ...more,
    ],
    'GET /api/v1/merchant-types': [{ key: 'shop', name: 'Shop', available: true }],
    'GET /api/v1/merchants': [
      { id: 'm1', name: 'Tesco', category_id: '1', type: 'shop', system: true, shared: true },
      { id: 'm2', name: 'Hill Farm', category_id: '1', type: null, system: false, shared: true },
    ],
    'GET /api/v1/category-rules': [],
    'GET /api/v1/accounts?include_closed=true': [],
    'GET /api/v1/categories/pending': [{ id: '9', name: 'Boats', added_by: 'Priya' }],
    'GET /api/v1/merchants/pending': [],
    'GET /api/v1/category-rules/pending': [],
    'POST /api/v1/categories/9/approve': null,
    'POST /api/v1/merchants': null,
  });
  const session = { profile_id: 'me', is_admin: isAdmin };
  return { calls, ...render(<Screen session={session} view={view} />) };
};

describe('CategoriesScreen', () => {
  it.each(['rows', 'cards'])('opens a category to its subcategories as %s', async (view) => {
    const { container } = show(true, view);
    await screen.findByText('Groceries');
    expect(screen.queryByText('Supermarket')).toBeNull();
    await click(/^Groceries/);
    expect(screen.getByText('Supermarket')).toBeTruthy();
    await click('Collapse all');
    expect(screen.queryByText('Supermarket')).toBeNull();
    expect(await axe(container)).toHaveNoViolations();
  });

  it.each(['rows', 'cards'])('marks a category awaiting approval as %s', async (view) => {
    show(true, view, [category('4', 'Hello', { shared: false })]);
    expect(await screen.findByText('(only you, until approved)')).toBeTruthy();
  });

  it('opens what a search finds', async () => {
    show();
    await userEvent.type(await screen.findByRole('searchbox'), 'super');
    expect(screen.getByText('Supermarket')).toBeTruthy();
    expect(screen.queryByText('Transfers')).toBeNull();
  });

  it('removes a category only once its name is typed', async () => {
    show();
    await click('Actions for Groceries');
    await click('Remove');
    const confirm = screen.getByRole('button', { name: 'Remove' });
    expect(confirm.disabled).toBe(true);
    await userEvent.type(screen.getByRole('textbox', { name: /to confirm/ }), 'Groceries');
    expect(confirm.disabled).toBe(false);
  });

  it('asks where the transactions of a removed category go', async () => {
    show();
    await click('Actions for Groceries');
    await click('Remove');
    expect(screen.getByRole('combobox', { name: /Move transactions to/ })).toBeTruthy();
  });

  it('never offers to remove a built-in category', async () => {
    show();
    await click('Actions for Transfers');
    expect(screen.queryByRole('button', { name: 'Remove' })).toBeNull();
    await click('Actions for Groceries');
    expect(screen.getByRole('button', { name: 'Remove' })).toBeTruthy();
  });

  it('gives a member no way to change shared categories', async () => {
    show(false);
    await click('Actions for Groceries');
    expect(screen.queryByRole('button', { name: 'Rename' })).toBeNull();
    expect(screen.queryByRole('button', { name: /approval/ })).toBeNull();
  });

  it('adds a merchant with a type on the Merchants page', async () => {
    const { calls } = show(true, 'rows', [], MerchantsScreen);
    await click('Add a merchant');
    await userEvent.type(screen.getByRole('textbox', { name: /Name/ }), 'Hill Farm');
    await userEvent.click(screen.getByRole('combobox', { name: 'Type' }));
    await userEvent.click(screen.getByRole('option', { name: 'Shop' }));
    await click('Save');
    expect(calls.map(([route]) => route)).toContain('POST /api/v1/merchants');
  });

  it.each(['rows', 'cards'])('lists and searches every merchant as %s', async (view) => {
    const { container } = show(true, view, [], MerchantsScreen);
    expect(await screen.findByText('Tesco')).toBeTruthy();
    await click('Actions for Tesco');
    expect(screen.queryByRole('button', { name: 'Remove' })).toBeNull();
    await click('Actions for Hill Farm');
    expect(screen.getByRole('button', { name: 'Remove' })).toBeTruthy();
    expect(await axe(container)).toHaveNoViolations();
    await userEvent.type(screen.getByRole('searchbox'), 'hill');
    expect(screen.queryByText('Tesco')).toBeNull();
  });

  it('lets the admin approve what a member added', async () => {
    const { calls } = show();
    await click(/approval pending/);
    await click('Approve Boats');
    expect(calls.map(([route]) => route)).toContain('POST /api/v1/categories/9/approve');
  });
});
