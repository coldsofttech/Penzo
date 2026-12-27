import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test, vi } from 'vitest';
import ListSelect from './ListSelect.jsx';

const options = [
  { value: '', label: 'Any bank' },
  { value: 'Axis', label: 'Axis' },
  { value: 'Monzo', label: 'Monzo' },
];

test('typing narrows a searchable list, and Enter picks the match', async () => {
  const onChoose = vi.fn();
  const user = userEvent.setup();
  render(<ListSelect searchable label="Bank" value="" options={options} onChoose={onChoose} />);
  const dropdown = screen.getByRole('combobox', { name: 'Bank' });

  await user.click(dropdown);
  const search = screen.getByRole('searchbox', { name: 'Search Bank' });
  expect(search).toHaveFocus();
  await user.type(search, 'zz');
  expect(screen.getByText('No matches')).toBeInTheDocument();
  await user.clear(search);
  await user.type(search, 'mon');
  expect(screen.getAllByRole('option')).toHaveLength(1);
  await user.keyboard('{Enter}');

  expect(onChoose).toHaveBeenCalledWith('Monzo');
  expect(dropdown).toHaveFocus();
  await user.keyboard('a');
  expect(screen.getByRole('searchbox', { name: 'Search Bank' })).toHaveValue('a');
});
