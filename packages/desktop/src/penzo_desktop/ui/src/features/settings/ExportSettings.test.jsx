import { fireEvent, render, screen } from '@testing-library/react';
import { expect, test, vi } from 'vitest';
import { exportFamily } from '../../api/exports/index.js';
import ExportSettings from './ExportSettings.jsx';

vi.mock('../../api/exports/index.js', () => ({ exportFamily: vi.fn(() => new Promise(() => {})) }));

test('exports in the format picked, after the warning', () => {
  render(<ExportSettings />);
  fireEvent.click(screen.getByRole('button', { name: 'Export family data' }));
  fireEvent.click(screen.getByRole('button', { name: /JSON/ }));
  expect(exportFamily).not.toHaveBeenCalled();
  fireEvent.click(screen.getByRole('button', { name: 'Export' }));
  expect(exportFamily).toHaveBeenCalledWith('json');
});
