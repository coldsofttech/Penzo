import { afterEach, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import AuthScreen from './AuthScreen.jsx';
import { FAMILY, mockApi } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

it('shows the family limit before any details are asked for', async () => {
  mockApi({
    'GET /api/v1/families': [FAMILY],
    'GET /api/v1/families/availability': { can_add: false },
    'GET /api/v1/families/f1/profiles': [],
  });
  render(<AuthScreen onSignedIn={() => {}} />);
  await userEvent.click(await screen.findByRole('button', { name: /New family.*PRO/ }));
  expect(screen.getByRole('alert')).toHaveTextContent('Room for one more family?');
  expect(screen.queryByLabelText('Family name')).toBeNull();
  await userEvent.click(screen.getByRole('button', { name: 'See Pro' }));
  expect(screen.getByRole('button', { name: 'Coming soon' })).toBeDisabled();
  await userEvent.click(screen.getByRole('button', { name: 'Not now' }));
  expect(screen.queryByRole('alert')).toBeNull();
});
