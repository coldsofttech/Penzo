import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import DeleteFamily from './DeleteFamily.jsx';
import { mockApi } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

const BLOCKING = 'GET /api/v1/session/family/blocking-profiles';
const click = async (name) => userEvent.click(await screen.findByRole('button', { name }));

describe('DeleteFamily', () => {
  it('names the profiles to delete first', async () => {
    mockApi({ [BLOCKING]: ['Ravi'] });
    render(<DeleteFamily familyName="Smith" />);
    await click('Delete family');

    expect(await screen.findByRole('alert')).toHaveTextContent('Ravi');
    expect(screen.queryByLabelText('Family password')).not.toBeInTheDocument();
  });

  it('asks for the password, and cancelling deletes nothing', async () => {
    const calls = mockApi({ [BLOCKING]: [], 'POST /api/v1/session/family/delete': null });
    render(<DeleteFamily familyName="Smith" />);
    await click('Delete family');
    await click('Cancel');
    expect(calls.map(([key]) => key)).toEqual([BLOCKING]);

    await click('Delete family');
    const confirm = screen.getAllByRole('button', { name: 'Delete family' }).at(-1);
    expect(confirm).toBeDisabled();
    await userEvent.type(screen.getByLabelText('Family password'), 'secret-password');
    await userEvent.click(confirm);

    expect(calls).toContainEqual([
      'POST /api/v1/session/family/delete',
      { password: 'secret-password' },
    ]);
  });
});
