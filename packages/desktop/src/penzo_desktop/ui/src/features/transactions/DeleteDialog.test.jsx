import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { axe } from 'vitest-axe';
import { mockApi } from '../../test/mockApi.js';
import DeleteDialog from './DeleteDialog.jsx';

const row = {
  amount_minor: -1000,
  currency: 'GBP',
  account_name: 'Everyday',
  transfer_id: 'x',
  transfer_account_name: 'Savings',
};

const show = (changes) =>
  render(<DeleteDialog row={{ ...row, ...changes }} onCancel={() => {}} onConfirm={() => {}} />);

describe('DeleteDialog', () => {
  it('names both accounts of a transfer', async () => {
    const { container } = show();

    expect(screen.getByText(/removed from both Everyday and Savings/)).toBeInTheDocument();
    expect(await axe(container)).toHaveNoViolations();
  });

  it('says how the balance changes, and that an imported one can come back', () => {
    show({ imported: true });

    expect(screen.getByText(/balance of Everyday goes up by £10.00/)).toBeInTheDocument();
    expect(screen.getByText(/Importing its statement again/)).toBeInTheDocument();
  });

  it('warns that the last row of a statement takes the file with it', async () => {
    mockApi({ 'GET /api/v1/transactions/t1/import': { rows: 1, file_name: 'feb.csv' } });
    show({ id: 't1', imported: true });

    expect(await screen.findByText(/last transaction from feb.csv/)).toBeInTheDocument();
  });

  it('says when the other side is kept', () => {
    show({ transfer_other_kept: true });

    expect(screen.getByText(/other side in Savings is kept/)).toBeInTheDocument();
  });
});
