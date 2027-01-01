import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { axe } from 'vitest-axe';
import TransactionDialog from './TransactionDialog.jsx';

const accounts = [
  { id: 'a1', name: 'Everyday', currency: 'GBP', type: 'current' },
  { id: 'a2', name: 'Savings', currency: 'GBP', type: 'savings' },
];
const categories = [
  {
    id: '6f67d708-06b1-5147-b8f3-853ac888fbaa',
    name: 'Refunds',
    type: 'income',
    system: false,
    parent_id: null,
  },
  { id: 't', name: 'Transfers', type: 'excluded', system: true, parent_id: null },
  { id: 'own', name: 'Between my accounts', type: 'excluded', system: true, parent_id: 't' },
  { id: 'else', name: 'Sent to or from others', type: 'excluded', system: true, parent_id: 't' },
];

const show = () => {
  const onSave = vi.fn();
  const view = render(
    <TransactionDialog
      accounts={accounts}
      categories={categories}
      onSave={onSave}
      onCancel={() => {}}
    />,
  );
  return { ...view, onSave, user: userEvent.setup() };
};

describe('TransactionDialog transfers', () => {
  it('swaps the merchant for the other account and saves both sides', async () => {
    const { container, onSave, user } = show();

    await user.click(screen.getByRole('checkbox', { name: 'Transfer' }));
    await user.type(screen.getByRole('textbox', { name: /Amount/ }), '10');
    expect(screen.queryByText('Merchant')).not.toBeInTheDocument();
    await user.click(screen.getByRole('combobox', { name: 'To' }));
    await user.click(screen.getByRole('option', { name: /Savings/ }));
    expect(screen.getByText('To Savings')).toBeInTheDocument();
    expect(await axe(container)).toHaveNoViolations();
    await user.click(screen.getByRole('button', { name: 'Save' }));

    expect(onSave).toHaveBeenCalledWith(
      expect.objectContaining({
        account_id: 'a1',
        amount_minor: -1000,
        category_id: 'own',
        transfer_account_id: 'a2',
        merchant: null,
      }),
    );
  });

  it('files a name under others, and asks where the money went', async () => {
    const { onSave, user } = show();

    await user.click(screen.getByRole('checkbox', { name: 'Transfer' }));
    await user.type(screen.getByRole('textbox', { name: /Amount/ }), '10');
    await user.click(screen.getByRole('button', { name: 'Save' }));
    expect(onSave).not.toHaveBeenCalled();

    await user.click(screen.getByRole('combobox', { name: 'To' }));
    await user.type(screen.getByRole('searchbox'), 'Asha{Enter}');
    await user.click(screen.getByRole('button', { name: 'Save' }));

    expect(onSave).toHaveBeenCalledWith(
      expect.objectContaining({ category_id: 'else', merchant: 'Asha' }),
    );
  });

  it('starts a refund under Refunds, even straight from a transfer', async () => {
    const { onSave, user } = show();

    await user.click(screen.getByRole('button', { name: 'Money in' }));
    await user.click(screen.getByRole('checkbox', { name: 'Transfer' }));
    await user.click(screen.getByRole('checkbox', { name: 'Refund' }));
    await user.type(screen.getByRole('textbox', { name: /Amount/ }), '10');
    await user.click(screen.getByRole('button', { name: 'Save' }));

    expect(onSave).toHaveBeenCalledWith(
      expect.objectContaining({
        category_id: '6f67d708-06b1-5147-b8f3-853ac888fbaa',
        amount_minor: 1000,
      }),
    );
  });

  it('offers to link a payment only for a refund', async () => {
    const { user } = show();
    const offer = () => screen.queryByRole('button', { name: 'Link to a payment' });

    await user.click(screen.getByRole('button', { name: 'Money in' }));
    expect(offer()).not.toBeInTheDocument();
    await user.click(screen.getByRole('checkbox', { name: 'Refund' }));
    expect(offer()).toBeInTheDocument();
  });
});

describe('TransactionDialog between currencies', () => {
  it('fills the amount from the rate and saves it with the fee', async () => {
    const onSave = vi.fn();
    const user = userEvent.setup();
    const rupees = { id: 'a3', name: 'Rupees', currency: 'INR', type: 'savings' };
    render(
      <TransactionDialog
        accounts={[...accounts, rupees]}
        categories={categories}
        onSave={onSave}
        onCancel={() => {}}
      />,
    );

    await user.click(screen.getByRole('checkbox', { name: 'Transfer' }));
    await user.type(screen.getByRole('textbox', { name: /^Amount$/ }), '1000');
    await user.click(screen.getByRole('combobox', { name: 'To' }));
    await user.click(screen.getByRole('option', { name: /Rupees/ }));
    await user.click(screen.getByText('Fee and exchange rate'));
    await user.type(screen.getByRole('textbox', { name: /^Fee in GBP/ }), '5');
    await user.type(screen.getByRole('textbox', { name: /^Exchange rate/ }), '105');
    expect(screen.getByRole('textbox', { name: 'Amount in INR' })).toHaveValue('104475.00');
    await user.click(screen.getByRole('button', { name: 'Save' }));

    expect(onSave).toHaveBeenCalledWith(
      expect.objectContaining({ transfer_fee_minor: 500, transfer_rate: '105' }),
    );
  });
});
