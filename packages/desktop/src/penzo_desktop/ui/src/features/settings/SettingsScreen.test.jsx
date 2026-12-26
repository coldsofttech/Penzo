import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import SettingsScreen from './SettingsScreen.jsx';
import { FAMILY, mockApi } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

const session = { family: FAMILY, tax_region: 'UK', read_only: false, is_admin: true };
const form = (name) => within(screen.getByRole('form', { name }));
const show = () => render(<SettingsScreen session={session} onSession={() => {}} />);

describe('SettingsScreen', () => {
  it('changes the password', async () => {
    const calls = mockApi({ 'POST /api/v1/session/password': null });
    show();
    const change = form('Change password');
    await userEvent.type(change.getByLabelText('Current password'), 'old-password-12');
    await userEvent.type(change.getByLabelText('New password'), 'new-password-12');
    await userEvent.type(change.getByLabelText('Repeat the new password'), 'new-password-12');
    await userEvent.click(change.getByRole('button', { name: 'Change' }));

    expect(await screen.findByText('Password changed.')).toBeInTheDocument();
    expect(calls).toHaveLength(1);
  });

  it('checks and replaces the recovery key', async () => {
    mockApi({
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
