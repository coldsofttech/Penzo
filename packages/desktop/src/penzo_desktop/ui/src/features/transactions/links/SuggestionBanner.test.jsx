import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { confirmTransfer, getTransferSuggestions } from '../../../api/links/index.js';
import SuggestionBanner from './SuggestionBanner.jsx';

vi.mock('../../../api/links/index.js', () => ({
  getTransferSuggestions: vi.fn(),
  confirmTransfer: vi.fn(),
  dismissTransfer: vi.fn(),
}));

const item = {
  out_id: 'o1',
  in_id: 'i1',
  date: '2026-01-02',
  in_date: '2026-01-02',
  from_account_name: 'Everyday',
  to_account_name: 'Savings',
  from_description: 'Out',
  to_description: 'In',
  amount_minor: 5000,
  currency: 'GBP',
  card_payment: false,
};

it('opens the suggestions and confirms one', async () => {
  const user = userEvent.setup();
  const onChanged = vi.fn();
  getTransferSuggestions.mockResolvedValue({ available: true, days: 3, items: [item] });
  confirmTransfer.mockResolvedValue(null);
  const { container } = render(<SuggestionBanner onChanged={onChanged} />);

  await user.click(await screen.findByRole('button', { name: /1 possible transfer to review/ }));
  expect((await axe(container)).violations).toEqual([]);
  getTransferSuggestions.mockResolvedValue({ available: true, days: 3, items: [] });
  await user.click(screen.getByRole('button', { name: 'Confirm' }));

  expect(confirmTransfer).toHaveBeenCalledWith(item);
  expect(onChanged).toHaveBeenCalled();
  expect(await screen.findByText('Nothing left to review.')).toBeTruthy();
});
