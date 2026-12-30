import { describe, expect, it, vi } from 'vitest';
import { cleanup, render, screen } from '@testing-library/react';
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

const show = (columns, changes, onView) =>
  render(
    <TransactionsTable
      items={[{ ...row, ...changes }]}
      onView={onView}
      columns={columns}
      lookups={{ accounts: [], categories: [], savedMerchants: [], merchantTypes: [] }}
      sort={{ column: 'date' }}
      onSort={() => {}}
      selection={{ ids: new Set(), set: () => {}, toggle: () => {} }}
    />,
  );

const heading = (name) => screen.queryByRole('columnheader', { name });

describe('TransactionsTable', () => {
  it('has a paperclip only on a row with a statement, and only when it can be viewed', () => {
    const paperclip = () => screen.queryByRole('button', { name: /View statement for Tesco/ });
    const onView = vi.fn();

    show([], {}, onView);
    expect(paperclip()).not.toBeInTheDocument();
    cleanup();
    show([], { has_statement: true });
    expect(paperclip()).not.toBeInTheDocument();
    cleanup();
    show([], { has_statement: true }, onView);
    paperclip().click();
    expect(onView).toHaveBeenCalledWith(expect.objectContaining({ id: 't1' }));
  });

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
