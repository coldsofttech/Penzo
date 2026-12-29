import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { mockApi } from '../../test/mockApi.js';
import TransactionsScreen from './TransactionsScreen.jsx';

const row = {
  id: 't1',
  account_id: 'a1',
  account_name: 'Jar',
  date: '2026-01-02',
  description: 'TESCO 42',
  amount_minor: -1250,
  currency: 'GBP',
  merchant: 'Tesco',
  category_id: 'c1',
  category_name: 'Groceries',
  note: null,
  imported: true,
  editable: true,
};
const PAGE = '/api/v1/transactions?page=1&page_size=10&sort=date';

const routes = (extra) => ({
  'POST /api/bridge/get_accounts_scope': { scope: 'own' },
  'GET /api/v1/accounts/transfer-targets': [],
  'GET /api/v1/accounts?include_closed=true': [
    { id: 'a1', name: 'Jar', currency: 'GBP', profile_id: 'p1', read_only: false },
  ],
  'GET /api/v1/categories': [{ id: 'c1', name: 'Groceries', parent_id: null }],
  'GET /api/v1/transactions/merchants': ['Tesco'],
  'GET /api/v1/merchants': [{ id: 'm1', name: 'Tesco', type: null }],
  'GET /api/v1/merchant-types': [],
  'POST /api/bridge/get_transaction_columns': ['date', 'category', 'account', 'amount'],
  'POST /api/bridge/set_transaction_columns': null,
  [`GET ${PAGE}`]: {
    items: [row],
    total_count: 1,
    totals: [
      { currency: 'GBP', money_in_minor: 0, money_out_minor: -1250, net_minor: -1250, count: 1 },
    ],
  },
  ...extra,
});

const show = () => render(<TransactionsScreen session={{ profile_id: 'p1' }} />);
const click = (name) => userEvent.click(screen.getByRole('button', { name }));

describe('TransactionsScreen', () => {
  it('lists transactions with their totals, and no delete for an imported one', async () => {
    mockApi(routes());
    show();

    expect(await screen.findByRole('rowheader', { name: /Tesco/ })).toBeInTheDocument();
    expect(await screen.findByRole('list', { name: 'Totals' })).toHaveTextContent('-£12.50');
    await click('Actions for Tesco on 02/01/2026');
    expect(screen.queryByRole('button', { name: 'Delete' })).not.toBeInTheDocument();
  });

  it('deletes only once confirm is typed', async () => {
    mockApi(
      routes({
        [`GET ${PAGE}`]: { items: [{ ...row, imported: false }], total_count: 1, totals: [] },
      }),
    );
    show();
    await userEvent.click(await screen.findByRole('button', { name: /^Actions for/ }));
    await click('Delete');
    const confirm = screen.getByRole('button', { name: 'Delete' });
    expect(confirm).toBeDisabled();
    await userEvent.type(screen.getByLabelText(/to confirm/), 'confirm');
    expect(confirm).toBeEnabled();
  });

  it('keeps the locked values out when an imported one is edited', async () => {
    const calls = mockApi(routes({ 'PATCH /api/v1/transactions/t1': row }));
    show();
    await screen.findByRole('rowheader', { name: /Tesco/ });
    await click('Actions for Tesco on 02/01/2026');
    await click('Edit');

    expect(screen.queryByLabelText('Amount')).not.toBeInTheDocument();
    await userEvent.type(screen.getByLabelText('Note'), 'Lunch');
    await click('Save');

    expect(calls).toContainEqual([
      'PATCH /api/v1/transactions/t1',
      { merchant: 'Tesco', note: 'Lunch', category_id: 'c1', description: 'TESCO 42' },
    ]);
  });

  it('restores the statement wording of an overridden description', async () => {
    const changed = { ...row, description: 'Weekly shop', original_description: 'TESCO 42' };
    mockApi(routes({ [`GET ${PAGE}`]: { items: [changed], total_count: 1, totals: [] } }));
    show();
    await screen.findByRole('rowheader', { name: /Tesco/ });
    await click('Actions for Tesco on 02/01/2026');
    await click('Edit');

    expect(screen.getByText('Original: TESCO 42')).toBeInTheDocument();
    await click('Restore original');

    expect(screen.getByLabelText('Description')).toHaveValue('TESCO 42');
    expect(screen.queryByText(/Original:/)).not.toBeInTheDocument();
  });

  it('adds money out in minor units', async () => {
    const calls = mockApi(routes({ 'POST /api/v1/transactions': row }));
    show();
    await userEvent.click(await screen.findByRole('button', { name: /Add a transaction/ }));
    await userEvent.type(screen.getByLabelText('Amount'), '4.5');
    await click('Save');

    const sent = calls.find(([key]) => key === 'POST /api/v1/transactions')[1];
    expect(sent).toMatchObject({ account_id: 'a1', amount_minor: -450 });
  });

  it('previews the transaction as it is typed', async () => {
    mockApi(routes());
    show();
    await userEvent.click(await screen.findByRole('button', { name: /Add a transaction/ }));
    await userEvent.type(screen.getByLabelText('Amount'), '4.5');
    await userEvent.click(screen.getByRole('combobox', { name: 'Merchant' }));
    await userEvent.type(screen.getByRole('searchbox', { name: 'Search Merchant' }), 'Costa');
    await userEvent.click(screen.getByRole('option', { name: 'Use "Costa"' }));

    const preview = screen.getByRole('region', { name: 'Preview' });
    expect(preview).toHaveTextContent('Costa');
    expect(preview).toHaveTextContent('-£4.50');
  });

  it('offers spend categories for money in only as a refund', async () => {
    const categories = [
      { id: 'c1', name: 'Groceries', type: 'spend', parent_id: null },
      { id: 'c2', name: 'Salary', type: 'income', parent_id: null },
    ];
    mockApi(routes({ 'GET /api/v1/categories': categories }));
    show();
    await userEvent.click(await screen.findByRole('button', { name: /Add a transaction/ }));
    await click('Money in');
    await userEvent.click(screen.getByRole('combobox', { name: 'Category' }));

    expect(screen.getByRole('option', { name: 'Salary' })).toBeInTheDocument();
    expect(screen.queryByRole('option', { name: 'Groceries' })).not.toBeInTheDocument();

    await userEvent.click(screen.getByRole('checkbox', { name: 'Refund' }));
    await userEvent.click(screen.getByRole('combobox', { name: 'Category' }));
    expect(screen.getByRole('option', { name: 'Groceries' })).toBeInTheDocument();
  });

  it('keeps a typed shop as a merchant under the category', async () => {
    const calls = mockApi(
      routes({
        'POST /api/v1/transactions': { ...row, merchant: 'Costa' },
        'POST /api/v1/merchants': {},
      }),
    );
    show();
    await userEvent.click(await screen.findByRole('button', { name: /Add a transaction/ }));
    await userEvent.type(screen.getByLabelText('Amount'), '3');
    await userEvent.click(screen.getByRole('combobox', { name: 'Merchant' }));
    await userEvent.type(screen.getByRole('searchbox', { name: 'Search Merchant' }), 'Costa');
    await userEvent.click(screen.getByRole('option', { name: 'Use "Costa"' }));
    await click('Save');

    expect(calls).toContainEqual(['POST /api/v1/merchants', { name: 'Costa', category_id: 'c1' }]);
  });

  it('hides a column and keeps the ranges in Filters', async () => {
    mockApi(routes());
    show();
    await screen.findByRole('rowheader', { name: /Tesco/ });
    expect(screen.queryByLabelText('From')).not.toBeInTheDocument();
    await click('Filters');
    expect(screen.getByLabelText('From')).toBeInTheDocument();

    await click('Columns');
    await userEvent.click(screen.getByRole('checkbox', { name: 'Category' }));

    expect(screen.queryByRole('columnheader', { name: 'Category' })).not.toBeInTheDocument();
  });

  it('offers Pro for a bulk change on the free plan', async () => {
    mockApi(routes());
    show();
    await userEvent.click(await screen.findByRole('checkbox', { name: /Select Tesco/ }));
    await click(/Apply changes/);

    expect(screen.getByText('Sorting many at once?')).toBeInTheDocument();
  });

  it('imports a statement from the header', async () => {
    mockApi(routes({ 'GET /api/v1/institutions': [] }));
    show();
    await userEvent.click(await screen.findByRole('button', { name: /Import statement/ }));

    expect(
      await screen.findByRole('heading', { name: 'Transactions - Import statement' }),
    ).toBeInTheDocument();
  });
});
