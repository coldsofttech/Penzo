import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, test, vi } from 'vitest';
import { mockApi } from '../../test/mockApi.js';
import LicenseBanner from './LicenseBanner.jsx';

const ENDING = { type: 'pro', status: 'ok', days_left: 7, notice: 7 };

test('warns, links to the license and can be closed', async () => {
  const calls = mockApi({
    'GET /api/v1/license': ENDING,
    'POST /api/v1/license/notice/dismiss': { ...ENDING, notice: null },
  });
  const onOpen = vi.fn();
  render(<LicenseBanner view="home" admin onOpen={onOpen} />);

  expect(await screen.findByText('Your Pro license expires in 7 days.')).toBeInTheDocument();
  await userEvent.click(screen.getByRole('button', { name: 'View license' }));
  expect(onOpen).toHaveBeenCalledWith('license');
  await userEvent.click(screen.getByRole('button', { name: 'Dismiss' }));
  expect(screen.queryByRole('status')).not.toBeInTheDocument();
  expect(calls.map(([key]) => key)).toContain('POST /api/v1/license/notice/dismiss');
});

test('shows nothing when no notice is due', async () => {
  const calls = mockApi({ 'GET /api/v1/license': { ...ENDING, notice: null } });
  render(<LicenseBanner view="home" admin={false} onOpen={vi.fn()} />);

  await waitFor(() => expect(calls.length).toBeGreaterThan(0));
  expect(new Set(calls.map(([key]) => key))).toEqual(new Set(['GET /api/v1/license']));
  expect(screen.queryByRole('status')).not.toBeInTheDocument();
});
