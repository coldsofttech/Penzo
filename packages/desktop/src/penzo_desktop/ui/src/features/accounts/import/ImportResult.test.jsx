import { render, screen } from '@testing-library/react';
import { expect, test } from 'vitest';
import { mockApi } from '../../../test/mockApi.js';
import ImportResult from './ImportResult.jsx';

const currency = { symbol: '£', exponent: 2, decimal_separator: '.', thousands_separator: ',' };

const show = (balanceCheck) =>
  render(
    <ImportResult
      summary={{ saved: 1, balance_check: balanceCheck }}
      account={{ id: 'a', name: 'Current' }}
      currency={currency}
    />,
  );

test.each([
  [{ status: 'failed', line: 3, difference_minor: -500 }, 'at line 3, out by £5.00'],
  [{ status: 'incomplete' }, 'an amount was not read'],
  [{ status: 'not_checked' }, 'the file has no balances'],
  [{ status: 'passed' }, 'Passed'],
  [{ status: 'locked' }, 'PRO'],
])('says how the balance check went: %o', (balanceCheck, text) => {
  show(balanceCheck);
  expect(screen.getByText(text, { exact: false })).toBeInTheDocument();
});

test('offers to undo the import where Pro allows it', async () => {
  mockApi({ 'GET /api/v1/addons/actions': { items: ['statements.undo'] } });
  render(
    <ImportResult
      summary={{ saved: 1, transaction_id: 't1', balance_check: { status: 'passed' } }}
      account={{ id: 'a', name: 'Current' }}
      currency={currency}
    />,
  );
  expect(await screen.findByRole('button', { name: 'Undo import' })).toBeInTheDocument();
});
