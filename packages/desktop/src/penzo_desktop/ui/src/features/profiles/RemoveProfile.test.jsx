import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ProfilesScreen from './ProfilesScreen.jsx';
import { mockApi, PROFILE, signedInRoutes } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

const RAVI = { ...PROFILE, id: 'p2', name: 'Ravi', archived_at: '2026-01-01T00:00:00Z' };
const MIA = { ...PROFILE, id: 'p3', name: 'Mia' };
const click = async (name) => userEvent.click(await screen.findByRole('button', { name }));

describe('removing a profile with accounts', () => {
  it('asks what happens to them', async () => {
    const calls = mockApi({
      ...signedInRoutes([MIA, PROFILE, RAVI]),
      'GET /api/v1/profiles/p2/accounts/count': { accounts: 2 },
      'DELETE /api/v1/profiles/p2?transfer_accounts_to=p1': null,
    });
    render(<ProfilesScreen session={{ profile_id: 'p1', is_admin: true, tax_region: 'UK' }} />);
    await click('Actions for Ravi');
    await click('Delete permanently');
    await userEvent.type(screen.getByLabelText(/to confirm/), 'Ravi');
    await click('Delete permanently');
    expect(await screen.findByText(/Ravi has 2 accounts/)).toBeInTheDocument();
    expect(screen.getByRole('radio', { name: /^Transfer the accounts/ })).toBeChecked();
    expect(screen.getByLabelText('Transfer to')).toHaveValue('p1');
    await click('Delete profile');

    expect(calls.map(([key]) => key)).toContain(
      'DELETE /api/v1/profiles/p2?transfer_accounts_to=p1',
    );
  });
});
