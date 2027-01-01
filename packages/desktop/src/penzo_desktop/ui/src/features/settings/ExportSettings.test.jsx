import { fireEvent, render, screen } from '@testing-library/react';
import { beforeEach, expect, test, vi } from 'vitest';
import { exportFamily } from '../../api/exports/index.js';
import { useAddonActions } from '../../hooks/useAddonActions.js';
import { useAddon } from '../../shared/components/AddonSlot/useAddon.js';
import ExportSettings from './ExportSettings.jsx';

vi.mock('../../api/exports/index.js', () => ({ exportFamily: vi.fn(() => new Promise(() => {})) }));
vi.mock('../../hooks/useAddonActions.js', () => ({ useAddonActions: vi.fn() }));
vi.mock('../../shared/components/AddonSlot/useAddon.js', () => ({ useAddon: vi.fn() }));

const plan = (pro) => {
  useAddon.mockReturnValue(pro ? {} : null);
  useAddonActions.mockReturnValue(() => pro);
};

beforeEach(() => plan(false));

test('names rules and regular payments only with Pro', () => {
  const { unmount } = render(<ExportSettings />);
  expect(screen.queryByText(/rules/)).toBeNull();
  expect(screen.queryByText('Regular payments and income')).toBeNull();
  unmount();

  plan(true);
  render(<ExportSettings />);
  expect(screen.getByText(/categories and rules that you added/)).toBeTruthy();
  expect(screen.getByText('Regular payments and income')).toBeTruthy();
});

test('exports in the format picked, after the warning', () => {
  render(<ExportSettings />);
  fireEvent.click(screen.getByRole('button', { name: 'Export family data' }));
  fireEvent.click(screen.getByRole('button', { name: /JSON/ }));
  expect(exportFamily).not.toHaveBeenCalled();
  fireEvent.click(screen.getByRole('button', { name: 'Export' }));
  expect(exportFamily).toHaveBeenCalledWith('json');
});
