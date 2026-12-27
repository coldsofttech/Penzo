import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ChangePassword from './ChangePassword.jsx';
import { mockApi } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

describe('ChangePassword', () => {
  it('changes the password', async () => {
    const calls = mockApi({ 'POST /api/v1/session/password': null });
    render(<ChangePassword admin />);
    await userEvent.type(screen.getByLabelText('Current password'), 'old-password-12');
    await userEvent.type(screen.getByLabelText('New password'), 'new-password-12');
    await userEvent.type(screen.getByLabelText('Repeat the new password'), 'new-password-12');
    await userEvent.click(screen.getByRole('button', { name: 'Change' }));

    expect(await screen.findByText('Password changed.')).toBeInTheDocument();
    expect(calls.filter(([key]) => key.startsWith('POST'))).toHaveLength(1);
  });
});
