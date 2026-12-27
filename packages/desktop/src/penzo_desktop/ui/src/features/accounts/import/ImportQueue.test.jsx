import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test, vi } from 'vitest';
import { importOptions, suggestAccount } from '../../../api/importers/index.js';
import ImportPanel from './ImportPanel.jsx';

vi.mock('../../../api/importers/index.js', () => ({
  importOptions: vi.fn(),
  suggestAccount: vi.fn(),
}));

const accounts = [{ id: 'a', name: 'Current', type: 'current', currency: 'GBP' }];
const file = (name) => new File(['x'], name, { type: 'text/csv' });
const picker = () => screen.getByLabelText('CSV or PDF statement');

test('takes several files in turn and lists those left out', async () => {
  importOptions.mockResolvedValue({ several_files: true });
  suggestAccount.mockResolvedValue({ account_id: null });
  const user = userEvent.setup();
  render(<ImportPanel accounts={accounts} onDone={vi.fn()} />);
  await vi.waitFor(() => expect(picker()).toHaveAttribute('multiple'));

  await user.upload(picker(), [file('jan.csv'), file('feb.csv')]);
  expect(screen.getByRole('status')).toHaveTextContent('File 1 of 2: jan.csv');
  await user.click(screen.getByRole('button', { name: 'Skip this file' }));
  expect(screen.getByRole('status')).toHaveTextContent('File 2 of 2: feb.csv');
  await user.click(screen.getByRole('button', { name: 'Skip this file' }));

  expect(screen.getByRole('status')).toHaveTextContent('Imported 0 of 2 files');
  expect(screen.getAllByText('Not imported')).toHaveLength(2);
});

test('takes one file without Pro', async () => {
  importOptions.mockResolvedValue({ several_files: false });
  render(<ImportPanel accounts={accounts} onDone={vi.fn()} />);

  expect(await screen.findByText('PRO')).toBeInTheDocument();
  expect(picker()).not.toHaveAttribute('multiple');
});
