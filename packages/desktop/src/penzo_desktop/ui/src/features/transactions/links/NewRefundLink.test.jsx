import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { getNewRefundCandidates } from '../../../api/links/index.js';
import NewRefundLink from './NewRefundLink.jsx';

vi.mock('../../../api/links/index.js', () => ({ getNewRefundCandidates: vi.fn() }));

const values = { account_id: 'a1', amount: '30.00', date: '2026-01-02' };
const payment = {
  id: 'p1',
  merchant: 'Amazon',
  date: '2026-01-01',
  account_name: 'Everyday',
  amount_minor: -5000,
  currency: 'GBP',
};

it('picks a payment for money that is not saved yet', async () => {
  const user = userEvent.setup();
  const onPick = vi.fn();
  getNewRefundCandidates.mockResolvedValue({ available: true, items: [payment] });
  const { container } = render(<NewRefundLink {...{ values, onPick }} currency="GBP" />);

  await user.click(screen.getByRole('button', { name: 'Link to a payment' }));
  await user.click(await screen.findByRole('button', { name: /^Link Amazon/ }));

  expect(getNewRefundCandidates).toHaveBeenCalledWith({
    account_id: 'a1',
    amount_minor: 3000,
    date: '2026-01-02',
    search: '',
  });
  expect(onPick).toHaveBeenCalledWith(payment);
  expect((await axe(container)).violations).toEqual([]);
});

it('waits for an amount', () => {
  const blank = { ...values, amount: '' };
  render(<NewRefundLink values={blank} currency="GBP" onPick={vi.fn()} />);

  expect(screen.getByRole('button', { name: 'Link to a payment' }).disabled).toBe(true);
});
