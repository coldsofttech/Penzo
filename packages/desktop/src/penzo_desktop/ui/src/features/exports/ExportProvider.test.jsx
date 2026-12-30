import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { expect, test, vi } from 'vitest';
import { getExport, startExport } from '../../api/exports/index.js';
import { EXPORT_FINISHED, useExports } from '../../shared/exports.js';
import ExportProvider from './ExportProvider.jsx';

vi.mock('../../api/exports/index.js', () => ({ startExport: vi.fn(), getExport: vi.fn() }));

function Start() {
  const { busy, start } = useExports();
  return (
    <button type="button" disabled={busy} onClick={() => start('csv', {}, vi.fn())}>
      Go
    </button>
  );
}

test('says it is preparing, then asks for the notification to be read', async () => {
  startExport.mockResolvedValue({ available: true, id: 'a', file_name: 'money.csv' });
  getExport.mockResolvedValue({ state: 'done', file_name: 'money.csv', error: '' });
  const finished = vi.fn();
  window.addEventListener(EXPORT_FINISHED, finished);
  render(
    <ExportProvider>
      <Start />
    </ExportProvider>,
  );
  fireEvent.click(screen.getByRole('button', { name: 'Go' }));
  expect(await screen.findByText('money.csv')).toBeTruthy();
  expect(screen.getByText('Preparing export…')).toBeTruthy();
  expect(screen.getByRole('button', { name: 'Go' }).disabled).toBe(true);
  await waitFor(() => expect(finished).toHaveBeenCalled(), { timeout: 3000 });
  expect(screen.queryByRole('status')).toBeNull();
});
