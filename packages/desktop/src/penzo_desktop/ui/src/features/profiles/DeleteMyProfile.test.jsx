import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import DeleteMyProfile from './DeleteMyProfile.jsx';
import { mockApi } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

const ARCHIVE = 'POST /api/v1/profiles/p1/archive';
const click = async (name) => userEvent.click(await screen.findByRole('button', { name }));

describe('DeleteMyProfile', () => {
  it('deletes only after the password is typed', async () => {
    const calls = mockApi({ [ARCHIVE]: {} });
    render(<DeleteMyProfile profile={{ id: 'p1', name: 'Ravi' }} />);
    await click('Delete my profile');

    const confirm = screen.getAllByRole('button', { name: 'Delete my profile' }).at(-1);
    expect(confirm).toBeDisabled();
    await userEvent.type(screen.getByLabelText(/Your password/), 'my-own-password');
    await userEvent.click(confirm);

    expect(calls).toContainEqual([ARCHIVE, { password: 'my-own-password' }]);
  });
});
