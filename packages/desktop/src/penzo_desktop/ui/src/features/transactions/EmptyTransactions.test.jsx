import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { axe } from 'vitest-axe';
import EmptyTransactions from './EmptyTransactions.jsx';

describe('EmptyTransactions', () => {
  it('invites a first transaction', async () => {
    const { container } = render(
      <EmptyTransactions canAdd>
        <button type="button">Add a transaction</button>
      </EmptyTransactions>,
    );
    expect(screen.getByText('No transactions yet.')).toBeTruthy();
    expect(screen.getByRole('button', { name: 'Add a transaction' })).toBeTruthy();
    expect((await axe(container)).violations).toEqual([]);
  });

  it('asks for an account when none can take one', () => {
    render(<EmptyTransactions canAdd={false} />);
    expect(screen.getByText(/Add an account in Accounts first/)).toBeTruthy();
  });

  it('offers to clear filters that match nothing', async () => {
    const onClear = vi.fn();
    render(<EmptyTransactions filtered canAdd onClear={onClear} />);
    await userEvent.click(screen.getByRole('button', { name: 'Clear filters' }));
    expect(onClear).toHaveBeenCalled();
  });
});
