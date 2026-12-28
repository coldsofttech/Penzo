import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { axe } from 'vitest-axe';
import TransactionsTable from './TransactionsTable.jsx';

const row = {
  id: 't1',
  date: '2026-01-02',
  description: 'TESCO 42',
  merchant: 'Tesco',
  amount_minor: -1250,
  currency: 'GBP',
  editable: false,
  category_name: 'Groceries',
};

const show = (columns) =>
  render(
    <TransactionsTable
      items={[row]}
      columns={columns}
      lookups={{ accounts: [], categories: [], savedMerchants: [], merchantTypes: [] }}
      sort={{ column: 'date' }}
      onSort={() => {}}
      selection={{ ids: new Set(), set: () => {}, toggle: () => {} }}
    />,
  );

const heading = (name) => screen.queryByRole('columnheader', { name });

describe('TransactionsTable', () => {
  it('keeps merchant and description together under Details', () => {
    show([]);

    expect(heading('Details')).toBeInTheDocument();
    expect(heading('Description')).not.toBeInTheDocument();
    expect(screen.getByRole('rowheader')).toHaveTextContent('TescoTESCO 42');
  });

  it.each(['merchant', 'description'])('splits Details when %s is picked', async (column) => {
    const { container } = show([column]);

    expect(heading('Details')).not.toBeInTheDocument();
    expect(heading('Merchant')).toBeInTheDocument();
    expect(heading('Description')).toBeInTheDocument();
    expect(screen.getByRole('rowheader')).toHaveTextContent(/^Tesco$/);
    expect(screen.getByRole('cell', { name: 'TESCO 42' })).toBeInTheDocument();
    expect(await axe(container)).toHaveNoViolations();
  });
});
