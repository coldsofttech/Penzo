import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test, vi } from 'vitest';
import * as addons from '../../api/addons/index.js';
import { categoriesApi } from '../../api/categories/index.js';
import PendingApproval from './PendingApproval.jsx';

const PENDING = [
  { id: 'a', kind: 'category', name: 'Vet', added_by: 'Alex' },
  { id: 'b', kind: 'category', name: 'Pets', added_by: 'Alex' },
];

test('approves the ticked entries and keeps those refused ticked', async () => {
  const approve = vi.spyOn(categoriesApi, 'approveMany').mockResolvedValue({
    done: ['a'],
    failed: [{ item: 'b', message: 'Already exists.' }],
  });
  vi.spyOn(addons, 'listAddonActions').mockResolvedValue({ items: ['categories.bulk-approve'] });
  const user = userEvent.setup();
  render(
    <PendingApproval
      pending={PENDING}
      pageSize={10}
      lists={{ categories: [] }}
      onChange={(work) => work()}
    />,
  );

  await user.click(screen.getByLabelText('Select all on this page'));
  await user.click(screen.getByRole('button', { name: 'Approve selected' }));
  await user.click(screen.getByRole('button', { name: 'Approve' }));

  expect(approve).toHaveBeenCalledWith(['a', 'b'], undefined);
  expect(await screen.findByRole('alert')).toHaveTextContent('Pets: Already exists.');
  expect(screen.getByLabelText('Select Pets')).toBeChecked();
  expect(screen.getByLabelText('Select Vet')).not.toBeChecked();
});

test('offers Pro for a bulk review on the free plan', async () => {
  vi.spyOn(addons, 'listAddonActions').mockResolvedValue({ items: [] });
  const user = userEvent.setup();
  render(<PendingApproval pending={PENDING} pageSize={10} lists={{ categories: [] }} />);

  await user.click(screen.getByLabelText('Select Vet'));
  await user.click(screen.getByRole('button', { name: /Dismiss selected/ }));

  expect(screen.getByText('Lots waiting for approval?')).toBeInTheDocument();
});
