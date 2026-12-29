import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { axe } from 'vitest-axe';
import { assignable } from '../../../shared/categoryOptions.js';
import FeeDialog from '../FeeDialog.jsx';
import FeeLink from './FeeLink.jsx';

const entry = {
  id: 'f1',
  fee_of_id: 't1',
  date: '2026-01-02',
  account_name: 'Everyday',
  currency: 'GBP',
  amount_minor: -500,
  note: null,
};

describe('FX fee links', () => {
  it('follows the link from the transfer to its fee', async () => {
    const onOpen = vi.fn();
    const transfer = { ...entry, id: 't1', fee_of_id: null, fee_id: 'f1' };
    render(<FeeLink transaction={{ ...transfer, transfer_fee_minor: 500 }} onOpen={onOpen} />);

    expect(screen.getByText('£5.00')).toBeInTheDocument();
    await userEvent.click(screen.getByRole('button', { name: 'Open fee' }));

    expect(onOpen).toHaveBeenCalledWith('f1');
  });

  it('opens the transfer from the fee, and saves only the note', async () => {
    const onOpen = vi.fn();
    const onSave = vi.fn();
    const { container } = render(
      <FeeDialog transaction={entry} onSave={onSave} onCancel={() => {}} onOpen={onOpen} />,
    );

    await userEvent.click(screen.getByRole('button', { name: 'Open transfer' }));
    await userEvent.type(screen.getByRole('textbox', { name: 'Note' }), 'Wise');
    expect(await axe(container)).toHaveNoViolations();
    await userEvent.click(screen.getByRole('button', { name: 'Save' }));

    expect(onOpen).toHaveBeenCalledWith('t1');
    expect(onSave).toHaveBeenCalledWith({ note: 'Wise' });
  });

  it('keeps FX fee out of the categories to choose', () => {
    const fee = { id: '45e6f742-a151-5dd2-ab8e-71518e9a0e5c' };

    expect(assignable([fee, { id: 'x' }])).toEqual([{ id: 'x' }]);
  });
});
