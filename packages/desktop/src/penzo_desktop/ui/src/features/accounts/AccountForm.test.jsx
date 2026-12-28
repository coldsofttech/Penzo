import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import AccountForm from './AccountForm.jsx';

const show = (props) => {
  const onSave = vi.fn();
  render(
    <AccountForm
      room={{}}
      currencies={['GBP', 'INR', 'USD']}
      institutions={[]}
      countries={['FR', 'GB', 'IN', 'US']}
      taxRegion="UK"
      onSave={onSave}
      onCancel={() => {}}
      {...props}
    />,
  );
  return onSave;
};
const country = () => screen.getByRole('combobox', { name: /^Country/ });

describe('AccountForm', () => {
  it('requires the bank, country and currency of a current account', () => {
    show({ startType: 'current' });
    expect(screen.getByRole('combobox', { name: 'Held with' })).toBeRequired();
    expect(country()).toBeRequired();
    expect(screen.getByRole('combobox', { name: 'Currency' })).toBeRequired();
  });

  it('leaves the institution and country of cash optional, with no account numbers', async () => {
    const onSave = show({ startType: 'cash' });
    expect(screen.getByRole('combobox', { name: 'Held with' })).not.toBeRequired();
    expect(screen.getByText('Details').closest('details')).toContainElement(
      screen.getByLabelText('Opening balance'),
    );
    await userEvent.selectOptions(country(), '');
    await userEvent.type(screen.getByLabelText('Nickname'), 'Jar');
    await userEvent.click(screen.getByRole('button', { name: 'Add account' }));
    expect(onSave).toHaveBeenCalledWith(expect.objectContaining({ country: null }));
  });

  it.each([
    ['GB', 'Sort code'],
    ['IN', 'IFSC code'],
    ['US', 'Routing number'],
  ])('asks for the bank code used in %s', async (code, label) => {
    show({ startType: 'savings' });
    await userEvent.selectOptions(country(), code);
    expect(screen.getByLabelText(label)).toBeInTheDocument();
    expect(screen.getByLabelText('Account number')).toBeInTheDocument();
  });

  it('asks only for the account number elsewhere', async () => {
    show({ startType: 'current' });
    await userEvent.selectOptions(country(), 'FR');
    expect(screen.queryByLabelText('Sort code')).not.toBeInTheDocument();
    expect(screen.getByLabelText('Account number')).toBeInTheDocument();
  });

  it('hides the previewed details until they are revealed', async () => {
    show({ startType: 'current' });
    await userEvent.type(screen.getByLabelText('Account number'), '12345678');
    await userEvent.type(screen.getByLabelText('Sort code'), '040004');
    expect(screen.getByTitle('Account number')).toHaveTextContent('•••• 5678');
    expect(screen.getByTitle('Sort code')).toHaveTextContent('••••');
    expect(screen.queryByText('04-00-04')).not.toBeInTheDocument();
  });

  it('explains a number that breaks the rules as it is typed', async () => {
    const rules = {
      identifiers: { account_number: { pattern: '[0-9]{8}', message: 'Eight digits.' } },
      countries: {},
    };
    show({ startType: 'current', rules });
    const number = screen.getByLabelText('Account number');
    await userEvent.type(number, '1234');
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    await userEvent.tab();
    expect(screen.getByRole('alert')).toHaveTextContent('Eight digits.');
    expect(number).toBeInvalid();
    await userEvent.type(number, '5678');
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
    expect(number).toBeValid();
  });

  it('clears a number the new country does not use', async () => {
    const account = {
      name: 'Main',
      institution: 'Acme',
      type: 'current',
      currency: 'GBP',
      country: 'GB',
      sort_code: '040004',
      account_number: '12345678',
    };
    const onSave = show({ account });
    await userEvent.selectOptions(country(), 'IN');
    await userEvent.click(screen.getByRole('button', { name: 'Save' }));
    expect(onSave).toHaveBeenCalledWith(
      expect.objectContaining({ sort_code: null, account_number: '12345678' }),
    );
  });
});

describe('closing from the edit form', () => {
  const account = { name: 'Main', type: 'current', currency: 'GBP', country: 'GB' };
  const form = (props) => (
    <AccountForm
      room={{}}
      currencies={['GBP']}
      institutions={[]}
      countries={['GB']}
      onSave={vi.fn()}
      onCancel={vi.fn()}
      {...props}
    />
  );

  it('offers closing and deleting only for a saved account', async () => {
    const onClose = vi.fn();
    const onDelete = vi.fn();
    const { unmount } = render(form({ account, onClose, onDelete }));
    await userEvent.click(screen.getByRole('button', { name: 'Delete account' }));
    expect(onDelete).toHaveBeenCalled();
    await userEvent.click(screen.getByRole('button', { name: 'Close account' }));
    expect(onClose).toHaveBeenCalled();
    unmount();
    render(form({}));
    expect(screen.queryByRole('button', { name: 'Close account' })).not.toBeInTheDocument();
  });
});

describe('viewing an account', () => {
  it('offers Reopen, and never Save, for a closed account', async () => {
    const onReopen = vi.fn();
    const account = { name: 'Old', type: 'cash', currency: 'GBP', closed_at: '2026-01-01' };
    render(
      <AccountForm
        viewing
        account={account}
        room={{}}
        currencies={['GBP']}
        institutions={[]}
        countries={['GB']}
        onReopen={onReopen}
      />,
    );
    for (const name of ['Save', 'Cancel', 'Edit']) {
      expect(screen.queryByRole('button', { name })).not.toBeInTheDocument();
    }
    await userEvent.click(screen.getByRole('button', { name: 'Reopen' }));
    expect(onReopen).toHaveBeenCalled();
  });

  it('is read only, with Edit in place of Save and Cancel', async () => {
    const onEdit = vi.fn();
    const account = { name: 'Main', type: 'current', currency: 'GBP', country: 'GB' };
    render(
      <AccountForm
        viewing
        account={account}
        room={{}}
        currencies={['GBP']}
        institutions={[]}
        countries={['GB']}
        onEdit={onEdit}
      />,
    );
    expect(screen.getByLabelText('Nickname')).toBeDisabled();
    for (const name of ['Save', 'Cancel', 'Close account', 'Delete account']) {
      expect(screen.queryByRole('button', { name })).not.toBeInTheDocument();
    }
    await userEvent.click(screen.getByRole('button', { name: 'Edit' }));
    expect(onEdit).toHaveBeenCalled();
  });
});
