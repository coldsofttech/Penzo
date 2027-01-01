import { render, screen } from '@testing-library/react';
import { axe } from 'vitest-axe';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import AccountTransactions from './AccountTransactions.jsx';

const account = { id: 'a1', name: 'Everyday', currency: 'GBP', type: 'current' };

beforeEach(() => {
  vi.stubGlobal(
    'fetch',
    vi.fn(async (url) => {
      const path = String(url);
      const body = path.includes('/transactions?') ? { items: [], total_count: 0, totals: [] } : [];
      return new Response(JSON.stringify(body));
    }),
  );
});

afterEach(() => vi.unstubAllGlobals());

describe('the transactions of an account', () => {
  it('asks only for that account and offers no account filter', async () => {
    const { container } = render(
      <AccountTransactions account={account} session={{ profile_id: 'p1' }} />,
    );
    expect(await screen.findByText('0 found')).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'Transactions' })).toBeInTheDocument();
    expect(fetch.mock.calls.some(([url]) => String(url).includes('account_id=a1'))).toBe(true);
    expect(screen.queryByText('All accounts')).not.toBeInTheDocument();
    expect(await axe(container)).toHaveNoViolations();
  });
});
