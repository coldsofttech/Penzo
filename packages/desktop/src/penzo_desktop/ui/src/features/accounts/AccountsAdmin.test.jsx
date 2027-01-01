import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import AccountsScreen from './AccountsScreen.jsx';
import { ACCOUNT, ROOM, click, show } from '../../test/accountsScreen.jsx';

afterEach(() => vi.unstubAllGlobals());

const MINE = { ...ACCOUNT, profile_id: 'p1' };
const THEIRS = { ...ACCOUNT, id: 'a2', name: 'Pot', profile_id: 'p2' };
const EVERYONE = {
  'GET /api/v1/accounts?include_closed=true&everyone=true': [MINE, THEIRS],
  'GET /api/v1/profiles?include_archived=true': [
    { id: 'p1', name: 'Asha' },
    { id: 'p2', name: 'Ravi' },
  ],
};

const showAdmin = () => {
  const { unmount } = show([], ROOM, EVERYONE);
  unmount();
  return render(
    <AccountsScreen session={{ tax_region: 'UK', profile_id: 'p1', is_admin: true }} />,
  );
};

describe('AccountsScreen for the admin', () => {
  it('starts on their own accounts and shows others on All profiles', async () => {
    showAdmin();
    expect(await screen.findByRole('button', { name: 'Main' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Pot' })).not.toBeInTheDocument();

    await click('All profiles');
    expect(screen.getByRole('button', { name: 'Pot' })).toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Actions for Main' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Actions for Pot' })).not.toBeInTheDocument();

    await click(/Filters/);
    const filters = within(screen.getByRole('list', { name: 'Filters' }));
    await userEvent.click(filters.getByRole('button', { name: /User name/ }));
    await userEvent.click(screen.getByRole('checkbox', { name: 'Ravi' }));

    expect(screen.getByRole('button', { name: 'Pot' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Main' })).not.toBeInTheDocument();
  });
});
