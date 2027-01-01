import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test } from 'vitest';
import PendingTable from './PendingTable.jsx';

const entry = (id, name, subcategory) => ({
  id,
  name,
  subcategory,
  kind: 'category',
  added_by: 'Alex',
});

test('selects only the type the list is narrowed to', async () => {
  const pending = [entry('1', 'Gifts given', false), entry('2', 'Festivals', true)];
  render(<PendingTable pending={pending} pageSize={10} lists={{ categories: [] }} />);
  await userEvent.click(screen.getByRole('button', { name: 'Subcategories (1)' }));
  expect(screen.queryByText('Gifts given')).toBeNull();
  await userEvent.click(screen.getByRole('checkbox', { name: 'Select all on this page' }));
  expect(screen.getByRole('status')).toHaveTextContent('1 selected');
});
