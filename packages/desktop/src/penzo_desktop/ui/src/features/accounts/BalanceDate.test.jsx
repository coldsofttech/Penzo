import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { show } from '../../shared/components/DateField/dates.js';
import AccountTableRow from './AccountTableRow.jsx';
import { tableRow } from './tableRows.js';

describe('the balance date in the table', () => {
  it('follows the net of transactions too', () => {
    const account = {
      id: 'a1',
      name: 'Everyday',
      type: 'current',
      currency: 'GBP',
      country: 'GB',
      balance_minor: null,
      net_minor: 500,
      net_date: '2026-11-30',
    };
    render(
      <table>
        <tbody>
          <AccountTableRow row={tableRow(account, false)} columns={[['balance']]} />
        </tbody>
      </table>,
    );
    expect(screen.getByText(`as at ${show('2026-11-30')}`)).toBeInTheDocument();
  });
});
