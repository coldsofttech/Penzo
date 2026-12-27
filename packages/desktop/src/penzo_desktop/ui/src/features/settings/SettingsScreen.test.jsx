import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import SettingsScreen from './SettingsScreen.jsx';
import { FAMILY, mockApi, signedInRoutes } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

const session = {
  family: FAMILY,
  tax_region: 'UK',
  read_only: false,
  is_admin: true,
  profile_id: 'p1',
};
const form = (name) => within(screen.getByRole('form', { name }));
const show = () => render(<SettingsScreen session={session} onSession={() => {}} />);

describe('SettingsScreen', () => {
  it('shows members only the tabs that are theirs', () => {
    mockApi(signedInRoutes());
    render(<SettingsScreen session={{ ...session, is_admin: false }} onSession={() => {}} />);
    expect(screen.queryByRole('button', { name: 'Family' })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'License' })).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Display' })).toHaveAttribute('aria-pressed', 'true');
  });

  it('checks and replaces the recovery key', async () => {
    mockApi({
      ...signedInRoutes(),
      'POST /api/v1/families/recovery-key/check': { valid: false },
      'POST /api/v1/session/recovery-key': { recovery_key: 'CCCC-DDDD' },
    });
    show();
    const check = form('Check my recovery key');
    await userEvent.type(check.getByLabelText('Recovery key'), 'AAAA');
    await userEvent.click(check.getByRole('button', { name: 'Check' }));
    expect(await screen.findByText('This key does not work.')).toBeInTheDocument();

    const replace = form('Replace the recovery key');
    await userEvent.type(replace.getByLabelText('Family password'), 'old-password-12');
    await userEvent.click(replace.getByRole('button', { name: 'Make a new key' }));
    expect(await screen.findByText('CCCC-DDDD')).toBeInTheDocument();
  });
});
