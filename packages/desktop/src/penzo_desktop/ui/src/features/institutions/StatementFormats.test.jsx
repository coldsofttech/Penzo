import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test, vi } from 'vitest';
import { deleteFormat, listAllFormats } from '../../api/importers/index.js';
import StatementFormats from './StatementFormats.jsx';

vi.mock('../../api/importers/index.js', () => ({
  listAllFormats: vi.fn(),
  renameFormat: vi.fn(),
  deleteFormat: vi.fn(),
}));

test('lists formats with their bank and type, and deletes one after asking', async () => {
  const format = {
    id: 'f',
    name: 'Monzo CSV',
    institution: 'Monzo',
    account_type: 'current',
    file_type: 'csv',
    mapping: { date: 'Date', description: 'Name' },
  };
  listAllFormats.mockResolvedValue([format]);
  deleteFormat.mockImplementation(async () => listAllFormats.mockResolvedValue([]));
  const user = userEvent.setup();
  render(<StatementFormats />);

  expect(await screen.findByRole('cell', { name: 'Current' })).toBeInTheDocument();
  expect(screen.getByRole('columnheader', { name: 'Columns' })).toBeInTheDocument();
  expect(screen.getByRole('cell', { name: 'CSV' })).toBeInTheDocument();
  const search = screen.getByRole('searchbox', { name: 'Search statement formats' });
  await user.type(search, 'zzz');
  expect(screen.getByText('No formats match')).toBeInTheDocument();
  await user.click(screen.getByRole('button', { name: 'Clear filters' }));
  await user.click(screen.getByRole('button', { name: 'Delete Monzo CSV' }));
  expect(screen.getByRole('button', { name: 'Delete' })).toBeDisabled();
  await user.type(screen.getByRole('textbox'), 'Monzo CSV');
  await user.click(screen.getByRole('button', { name: 'Delete' }));

  expect(deleteFormat).toHaveBeenCalledWith('f');
  expect(await screen.findByText(/No formats yet/)).toBeInTheDocument();
});
