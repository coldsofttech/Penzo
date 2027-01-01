import { render, screen } from '@testing-library/react';
import { StrictMode } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { AccountStatements } from './AccountStatements.jsx';

const STATEMENT = {
  id: 's1',
  file_name: 'march.csv',
  imported_at: '2026-04-02T09:00:00Z',
  period_start: '2026-03-01',
  period_end: '2026-03-31',
  transactions: 12,
  transaction_id: 't1',
  has_file: true,
};

function answer(statements) {
  vi.stubGlobal(
    'fetch',
    vi.fn(async (url) =>
      Response.json(String(url).includes('/statements') ? statements : { items: [] }),
    ),
  );
}

const view = () =>
  render(
    <StrictMode>
      <AccountStatements account={{ id: 'a1' }} onChanged={() => {}} />
    </StrictMode>,
  );

afterEach(() => vi.unstubAllGlobals());

describe('the statements of an account', () => {
  it('lists each one, offering nothing without Pro', async () => {
    answer([STATEMENT]);
    const { container } = view();
    expect(await screen.findByRole('cell', { name: 'march.csv' })).toBeInTheDocument();
    expect(screen.getByRole('cell', { name: '12' })).toBeInTheDocument();
    expect(screen.queryByRole('button')).not.toBeInTheDocument();
    expect(await axe(container)).toHaveNoViolations();
  });

  it('says when nothing has been imported', async () => {
    answer([]);
    view();
    expect(await screen.findByText('No statements have been imported yet.')).toBeInTheDocument();
  });
});
