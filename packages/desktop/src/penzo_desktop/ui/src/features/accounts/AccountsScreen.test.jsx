import { afterEach, describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import AccountsScreen from './AccountsScreen.jsx';
import { ACCOUNT, ROOM, click, show } from '../../test/accountsScreen.jsx';
import { mockApi } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

describe('AccountsScreen', () => {
  it('adds an account of a type with room', async () => {
    const { calls, container } = show([], ROOM, { 'POST /api/v1/accounts': ACCOUNT });
    await click('Add an account');
    await userEvent.type(screen.getByLabelText('Nickname'), 'Pot');
    await userEvent.type(screen.getByRole('combobox', { name: 'Held with' }), 'Acme');
    expect(await axe(container)).toHaveNoViolations();
    await click('Add account');

    expect(calls).toContainEqual([
      'POST /api/v1/accounts',
      { name: 'Pot', institution: 'Acme', type: 'savings', currency: 'GBP', country: 'GB' },
    ]);
  });

  it('shows the prompt instead of the form when every type is full', async () => {
    show([ACCOUNT], { current: false, savings: false, credit: false });
    await click(/Add an account/);
    expect(screen.getByRole('alert')).toHaveTextContent('Another account to keep track of?');
  });

  it('starts from a quick-start type and previews the card', async () => {
    show([]);
    await click('Cash');
    expect(screen.getByRole('combobox', { name: 'Type' })).toHaveTextContent('Cash');
    await userEvent.type(screen.getByLabelText('Nickname'), 'Jar');
    expect(screen.getByRole('figure')).toHaveTextContent('Jar');
  });

  it('keeps the chosen type when a full one is picked', async () => {
    show([]);
    await click('Add an account');
    const type = screen.getByRole('combobox', { name: 'Type' });
    await userEvent.click(type);
    await userEvent.click(screen.getByRole('option', { name: /^Current/ }));
    expect(type).toHaveTextContent('Savings');
    expect(screen.getByRole('alert')).toHaveTextContent('Another account to keep track of?');
  });

  it('picks a type with the keyboard', async () => {
    const { container } = show([]);
    await click('Add an account');
    const type = screen.getByRole('combobox', { name: 'Type' });
    type.focus();

    await userEvent.keyboard('{ArrowDown}{ArrowDown}');
    expect(await axe(container)).toHaveNoViolations();
    await userEvent.keyboard('{Enter}');

    expect(type).toHaveTextContent('Credit card or finance');
    expect(type).toHaveAttribute('aria-expanded', 'false');
  });

  it('suggests institutions and accepts a picked one', async () => {
    const { container } = show([], ROOM, {
      'GET /api/v1/institutions': [{ name: 'Axis' }, { name: 'Barclays' }],
    });
    await click('Add an account');
    const institution = screen.getByRole('combobox', { name: 'Held with' });

    await userEvent.type(institution, 'bar');
    const list = screen.getByRole('listbox', { name: 'Banks & companies' });
    expect(within(list).getAllByRole('option')).toHaveLength(1);
    expect(await axe(container)).toHaveNoViolations();
    await userEvent.keyboard('{ArrowDown}{Enter}');

    expect(institution).toHaveValue('Barclays');
    expect(institution).toHaveAttribute('aria-expanded', 'false');
  });

  it('keeps filtering an institution typed in full, in our spelling', async () => {
    show([], ROOM, { 'GET /api/v1/institutions': [{ name: 'Axis' }, { name: 'HSBC' }] });
    await click('Add an account');
    const institution = screen.getByRole('combobox', { name: 'Held with' });

    await userEvent.type(institution, 'hsbc');
    expect(institution).toHaveValue('HSBC');
    expect(screen.queryByRole('option', { name: 'Axis' })).not.toBeInTheDocument();

    await userEvent.tab();
    await userEvent.click(institution);
    expect(screen.getByRole('option', { name: 'Axis' })).toBeInTheDocument();
  });

  it('follows the country with its currency and institutions', async () => {
    show([], ROOM, {
      'GET /api/v1/currencies': ['GBP', 'INR'],
      'GET /api/v1/countries': ['GB', 'IN', 'US'],
      'GET /api/v1/institutions': [
        { name: 'Anywhere', country: null },
        { name: 'Leeds Bank', country: 'GB' },
      ],
    });
    await click('Add an account');

    await userEvent.selectOptions(screen.getByRole('combobox', { name: 'Country' }), 'IN');
    expect(screen.getByRole('combobox', { name: 'Currency' })).toHaveValue('INR');

    await userEvent.click(screen.getByRole('combobox', { name: 'Held with' }));
    expect(screen.getByRole('option', { name: 'Anywhere' })).toBeInTheDocument();
    expect(screen.queryByRole('option', { name: 'Leeds Bank' })).not.toBeInTheDocument();
  });

  it('lists an account in the chosen view and closes its menu on Escape', async () => {
    mockApi({
      'GET /api/v1/accounts?include_closed=true': [ACCOUNT],
      'GET /api/v1/accounts/availability': ROOM,
      'GET /api/v1/accounts/identifier-rules': { identifiers: {}, countries: {} },
      'GET /api/v1/currencies': ['GBP'],
      'GET /api/v1/countries': ['GB', 'IN', 'US'],
      'GET /api/v1/institutions': [],
    });
    const { container } = render(<AccountsScreen session={{ tax_region: 'UK' }} view="rows" />);
    await click('Actions for Main');
    expect(screen.getByRole('button', { name: 'Edit' })).toBeInTheDocument();
    expect(screen.getByRole('table', { name: 'Accounts' })).toBeInTheDocument();
    expect(await axe(container)).toHaveNoViolations();

    await userEvent.keyboard('{Escape}');

    expect(screen.queryByRole('button', { name: 'Edit' })).not.toBeInTheDocument();
  });

  it('sorts the rows by the clicked header', async () => {
    const other = { ...ACCOUNT, id: 'a2', name: 'Bills', currency: 'INR' };
    mockApi({
      'GET /api/v1/accounts?include_closed=true': [ACCOUNT, other],
      'GET /api/v1/accounts/availability': ROOM,
      'GET /api/v1/accounts/identifier-rules': { identifiers: {}, countries: {} },
      'GET /api/v1/currencies': ['GBP', 'INR'],
      'GET /api/v1/countries': ['GB'],
      'GET /api/v1/institutions': [],
    });
    render(<AccountsScreen session={{ tax_region: 'UK' }} view="rows" />);
    const names = () => screen.getAllByRole('rowheader').map((cell) => cell.textContent);

    await screen.findByRole('table');
    expect(names()).toEqual(['Bills', 'Main']);
    await click('Currency');
    expect(names()).toEqual(['Main', 'Bills']);
    await click('Currency');
    expect(names()).toEqual(['Bills', 'Main']);
    expect(screen.getByRole('columnheader', { name: 'Currency' })).toHaveAttribute(
      'aria-sort',
      'descending',
    );
  });

  it('says what deleting removes before deleting', async () => {
    const { calls } = show([{ ...ACCOUNT, read_only: true }], ROOM, {
      'GET /api/v1/accounts/a1/contents': { statements: 2, transactions: 9 },
      'DELETE /api/v1/accounts/a1': null,
    });
    await click('Actions for Main');
    await click('Delete');
    const dialog = await screen.findByRole('dialog', { name: 'Delete Main' });
    expect(dialog).toHaveTextContent('Statements2Transactions9');
    expect(await axe(dialog)).toHaveNoViolations();
    // A read-only account cannot be closed, so that is not offered.
    expect(screen.queryByRole('button', { name: 'Close account instead' })).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Delete account' })).toBeDisabled();
    await userEvent.type(screen.getByRole('textbox', { name: /to confirm/ }), 'Main');
    await click('Delete account');

    expect(calls.map(([key]) => key)).toContain('DELETE /api/v1/accounts/a1');
  });
});
