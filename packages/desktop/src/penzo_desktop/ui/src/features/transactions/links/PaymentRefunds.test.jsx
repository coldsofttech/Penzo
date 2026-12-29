import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { getRefunds, unlinkRefund } from '../../../api/links/index.js';
import PaymentRefunds from './PaymentRefunds.jsx';

vi.mock('../../../api/links/index.js', () => ({ getRefunds: vi.fn(), unlinkRefund: vi.fn() }));

const transaction = { id: 'p1', refunded_minor: 3000, currency: 'GBP' };
const refund = {
  id: 'r1',
  merchant: 'Amazon',
  date: '2026-12-23',
  account_name: 'Everyday',
  amount_minor: 3000,
  currency: 'GBP',
  editable: true,
};

it('lists the refunds of a payment and unlinks one', async () => {
  const user = userEvent.setup();
  const onLinked = vi.fn();
  getRefunds.mockResolvedValue([refund]);
  unlinkRefund.mockResolvedValue(null);
  const { container } = render(<PaymentRefunds {...{ transaction, onLinked }} />);

  const button = await screen.findByRole('button', { name: /Unlink Amazon/ });
  expect((await axe(container)).violations).toEqual([]);
  await user.click(button);

  expect(unlinkRefund).toHaveBeenCalledWith('r1');
  expect(onLinked).toHaveBeenCalled();
});
