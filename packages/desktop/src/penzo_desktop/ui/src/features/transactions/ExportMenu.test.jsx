import { fireEvent, render, screen } from '@testing-library/react';
import { expect, test } from 'vitest';
import ExportMenu from './ExportMenu.jsx';
import { exportRequest } from './exportRequest.js';
import { NO_FILTERS } from './query.js';

const open = (unlocked) => {
  render(<ExportMenu request={() => ({})} unlocked={unlocked} run={() => {}} />);
  fireEvent.click(screen.getByRole('button', { name: 'Export transactions' }));
};

test('offers Excel and PDF only when the add-on carries them out', () => {
  open(() => false);
  expect(screen.getByRole('button', { name: /CSV/ })).toBeTruthy();
  expect(screen.queryByRole('button', { name: /Excel|PDF/ })).toBeNull();
});

test('offers Excel and PDF with the add-on', () => {
  open(() => true);
  expect(screen.getByRole('button', { name: /Excel/ })).toBeTruthy();
  expect(screen.getByRole('button', { name: /PDF/ })).toBeTruthy();
});

test('asks for every page of the list as filtered and sorted', () => {
  const list = {
    filters: { ...NO_FILTERS, search: ' tea ' },
    sort: { column: 'amount', descending: false },
  };
  const asked = exportRequest(list, ['date'], false, 'acc');
  expect(asked.filters).toMatchObject({ search: 'tea', account_id: 'acc' });
  expect(asked.filters.page).toBeUndefined();
  expect(asked).toMatchObject({ sort: 'amount', descending: false, columns: ['date'] });
});
