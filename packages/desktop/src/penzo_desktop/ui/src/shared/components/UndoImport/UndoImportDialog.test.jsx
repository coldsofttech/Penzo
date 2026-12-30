import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import { axe } from 'vitest-axe';
import { mockApi } from '../../../test/mockApi.js';
import UndoImportDialog from './UndoImportDialog.jsx';

const found = {
  file_name: 'feb.csv',
  imported_at: '2026-02-03T10:00:00Z',
  rows: 4,
  edited: 1,
  amount_minor: -1550,
  currency: 'GBP',
};

describe('UndoImportDialog', () => {
  it('says what goes and how the balance changes', async () => {
    mockApi({ 'GET /api/v1/transactions/t1/import': found });
    const { container } = render(<UndoImportDialog id="t1" onCancel={() => {}} />);

    expect(await screen.findByText(/4 transaction\(s\)/)).toBeInTheDocument();
    expect(screen.getByText(/feb.csv/)).toBeInTheDocument();
    expect(screen.getByText(/1 of them have your own/)).toBeInTheDocument();
    expect(screen.getByText(/goes up by £15.50/)).toBeInTheDocument();
    expect(await axe(container)).toHaveNoViolations();
  });
});
