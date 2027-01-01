import { afterEach, describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ProfilesScreen from './ProfilesScreen.jsx';
import { mockApi, PROFILE, signedInRoutes } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

const ADDED = { ...PROFILE, name: 'Kid', temporary_password: 'abcd-efgh' };

const click = async (name) => userEvent.click(await screen.findByRole('button', { name }));
const act = async (action, name = 'Asha') => {
  await click(`Actions for ${name}`);
  await click(action);
};
const show = (admin = true, view = 'rows') => {
  const session = { profile_id: admin ? 'p0' : 'p1', is_admin: admin, tax_region: 'UK' };
  return render(<ProfilesScreen session={session} view={view} />);
};

describe('ProfilesScreen', () => {
  it('adds a junior with a date of birth', async () => {
    const calls = mockApi({ ...signedInRoutes([]), 'POST /api/v1/profiles': ADDED });
    const { container } = show();
    await click('Add a profile');
    await userEvent.type(screen.getByLabelText('Name'), 'Kid');
    await userEvent.click(screen.getByRole('combobox', { name: 'Type' }));
    await userEvent.click(screen.getByRole('option', { name: /Junior/ }));
    await userEvent.type(screen.getByLabelText('Date of birth'), '17/05/2018');
    expect(await axe(container)).toHaveNoViolations();
    await click('Save');

    expect(await screen.findByText('abcd-efgh')).toBeInTheDocument();
    expect(calls).toContainEqual([
      'POST /api/v1/profiles',
      {
        name: 'Kid',
        avatar: 'star',
        tax_region: 'UK',
        date_of_birth: '2018-05-17',
        type: 'junior',
      },
    ]);
  });

  it('edits and archives a profile, asking first', async () => {
    const calls = mockApi({
      ...signedInRoutes(),
      'PATCH /api/v1/profiles/p1': PROFILE,
      'POST /api/v1/profiles/p1/archive': PROFILE,
    });
    show();
    await act('Edit');
    await click('Save');
    await act('Delete');
    expect(calls.map(([key]) => key)).not.toContain('POST /api/v1/profiles/p1/archive');
    await click('Delete profile');

    expect(calls.map(([key]) => key)).toEqual(
      expect.arrayContaining(['PATCH /api/v1/profiles/p1', 'POST /api/v1/profiles/p1/archive']),
    );
  });

  it('deletes an archived profile permanently once its name is typed', async () => {
    const calls = mockApi({
      ...signedInRoutes([{ ...PROFILE, archived_at: '2026-01-01T00:00:00Z' }]),
      'DELETE /api/v1/profiles/p1': null,
      'GET /api/v1/profiles/p1/accounts/count': { accounts: 0 },
    });
    show();
    await act('Delete permanently');
    expect(screen.getByRole('button', { name: 'Delete permanently' })).toBeDisabled();
    await userEvent.type(screen.getByLabelText(/to confirm/), 'Asha');
    await click('Delete permanently');

    expect(calls.map(([key]) => key)).toContain('DELETE /api/v1/profiles/p1');
  });

  it.each(['rows', 'cards'])('lists profiles as %s, accessibly', async (view) => {
    mockApi(signedInRoutes());
    const session = { profile_id: 'p1', is_admin: true, tax_region: 'UK' };
    const { container } = render(<ProfilesScreen session={session} view={view} />);

    expect(await screen.findByRole('button', { name: 'Actions for Asha' })).toBeInTheDocument();
    expect(screen.getByText('Admin')).toHaveClass('admin-badge');
    expect(screen.getByText('Active')).toBeInTheDocument();
    expect(await axe(container)).toHaveNoViolations();
  });

  it.each(['rows', 'cards'])('opens a profile to view from %s, then edits it', async (view) => {
    mockApi(signedInRoutes());
    const { container } = show(true, view);
    await click(view === 'rows' ? 'Asha' : 'View Asha');

    expect(screen.getByLabelText('Name')).toBeDisabled();
    expect(screen.queryByRole('button', { name: 'Save' })).not.toBeInTheDocument();
    expect(await axe(container)).toHaveNoViolations();
    await click('Edit');
    expect(screen.getByLabelText('Name')).toBeEnabled();
    expect(screen.getByRole('button', { name: 'Delete' })).toBeInTheDocument();
  });

  it('searches and filters the list', async () => {
    mockApi(signedInRoutes());
    show();
    const search = await screen.findByRole('searchbox', { name: 'Search profiles' });
    await userEvent.type(search, 'zzz');

    expect(screen.getByText('No profiles match these filters.')).toBeInTheDocument();
    await click('Show all');
    expect(screen.getByRole('button', { name: 'Actions for Asha' })).toBeInTheDocument();
  });

  it('offers to make a grown junior an adult', async () => {
    const calls = mockApi({
      ...signedInRoutes(),
      'GET /api/v1/profiles/due-for-adulthood': [{ ...PROFILE, id: 'p2', name: 'Kid' }],
      'POST /api/v1/profiles/p2/convert-to-adult': PROFILE,
    });
    show();
    await click('Make Kid an adult');

    expect(calls.map(([key]) => key)).toContain('POST /api/v1/profiles/p2/convert-to-adult');
  });

  it('lets a member change their own details', async () => {
    const calls = mockApi({ ...signedInRoutes(), 'PATCH /api/v1/profiles/p1': PROFILE });
    show(false);
    expect(await screen.findByRole('heading', { level: 1 })).toHaveTextContent('My profile');
    await click('Save');

    expect(await screen.findByText('Profile saved.')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Add a profile' })).not.toBeInTheDocument();
    expect(screen.queryByRole('heading', { name: 'Edit Asha' })).not.toBeInTheDocument();
    expect(calls).toContainEqual([
      'PATCH /api/v1/profiles/p1',
      {
        name: 'Asha',
        avatar: 'bird',
        tax_region: PROFILE.tax_region,
        date_of_birth: PROFILE.date_of_birth,
      },
    ]);
  });
});
