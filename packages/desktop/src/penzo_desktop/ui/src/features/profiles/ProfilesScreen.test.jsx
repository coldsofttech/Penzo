import { afterEach, describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ProfilesScreen from './ProfilesScreen.jsx';
import { mockApi, PROFILE, signedInRoutes } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

const click = async (name) => userEvent.click(await screen.findByRole('button', { name }));
const show = () => render(<ProfilesScreen taxRegion="UK" onChoose={() => {}} />);

describe('ProfilesScreen', () => {
  it('states that profiles are not a security boundary', async () => {
    mockApi(signedInRoutes());
    show();
    expect(await screen.findByText(/not a security boundary/)).toBeInTheDocument();
  });

  it('adds a junior with a date of birth', async () => {
    const calls = mockApi({ ...signedInRoutes([]), 'POST /api/v1/profiles': PROFILE });
    const { container } = show();
    await click('Add the first profile');
    await click('Add a profile');
    await userEvent.type(screen.getByLabelText('Name'), 'Kid');
    await userEvent.selectOptions(screen.getByLabelText('Type'), 'junior');
    await userEvent.type(screen.getByLabelText('Date of birth'), '2018-05-17');
    expect(await axe(container)).toHaveNoViolations();
    await click('Save');

    expect(await screen.findByRole('heading', { name: 'Manage profiles' })).toBeInTheDocument();
    expect(calls).toContainEqual([
      'POST /api/v1/profiles',
      {
        name: 'Kid',
        avatar: 'fox',
        tax_region: 'UK',
        date_of_birth: '2018-05-17',
        type: 'junior',
      },
    ]);
  });

  it('edits, archives and removes a profile, asking before removing', async () => {
    const calls = mockApi({
      ...signedInRoutes(),
      'PATCH /api/v1/profiles/p1': PROFILE,
      'POST /api/v1/profiles/p1/archive': PROFILE,
      'DELETE /api/v1/profiles/p1': null,
    });
    show();
    await click('Manage profiles');
    await click('Edit Asha');
    await click('Save');
    await click('Archive Asha');
    await click('Remove Asha');
    expect(calls.map(([key]) => key)).not.toContain('DELETE /api/v1/profiles/p1');
    await click('Confirm removing Asha');

    const keys = calls.map(([key]) => key);
    expect(keys).toEqual(
      expect.arrayContaining([
        'PATCH /api/v1/profiles/p1',
        'POST /api/v1/profiles/p1/archive',
        'DELETE /api/v1/profiles/p1',
      ]),
    );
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
});
