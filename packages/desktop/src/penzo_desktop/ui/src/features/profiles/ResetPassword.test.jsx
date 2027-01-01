import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ProfilesScreen from './ProfilesScreen.jsx';
import { mockApi, PROFILE, signedInRoutes } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

const RAVI = { ...PROFILE, id: 'p2', name: 'Ravi' };
const RESET = 'POST /api/v1/profiles/p2/reset-password';
const click = async (name) => userEvent.click(await screen.findByRole('button', { name }));

describe('resetting a password', () => {
  it('asks first, then shows the password in a popup to copy', async () => {
    const user = userEvent.setup();
    const calls = mockApi({
      ...signedInRoutes([PROFILE, RAVI]),
      [RESET]: { temporary_password: 'abcd-efgh' },
    });
    render(<ProfilesScreen session={{ profile_id: 'p1', is_admin: true, tax_region: 'UK' }} />);
    await click('Actions for Ravi');
    await click('Reset password');
    expect(calls.map(([key]) => key)).not.toContain(RESET);

    await click('Reset password');
    expect(await screen.findByRole('dialog', { name: 'Temporary password' })).toHaveTextContent(
      'abcd-efgh',
    );

    await user.click(screen.getByRole('button', { name: 'Copy password' }));
    expect(await navigator.clipboard.readText()).toBe('abcd-efgh');

    await click('Done');
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
  });
});
