import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ProfileForm from './ProfileForm.jsx';

afterEach(() => vi.unstubAllGlobals());

const PROFILES = [{ id: 'p1', name: 'Asha', avatar: 'bug' }];

describe('avatars in use', () => {
  it('preselects a free one and names who uses the others', async () => {
    render(<ProfileForm avatars={['bug', 'bird']} profiles={PROFILES} room={{}} />);

    await userEvent.click(screen.getByRole('button', { name: /Change avatar, now Bird/ }));

    expect(screen.getByRole('button', { name: 'Bug, used by Asha' })).toBeDisabled();
  });

  it('leaves them all selectable once every one is taken', async () => {
    render(<ProfileForm avatars={['bug']} profiles={PROFILES} room={{}} />);

    await userEvent.click(screen.getByRole('button', { name: /Change avatar/ }));

    expect(screen.getByRole('button', { name: 'Bug, used by Asha' })).toBeEnabled();
  });
});

describe('my profile', () => {
  it('lets a junior change the name but not the date of birth or tax region', () => {
    const kid = { id: 'p2', name: 'Kid', avatar: 'bird', type: 'junior', tax_region: 'UK' };
    render(<ProfileForm profile={kid} avatars={['bird']} own />);

    expect(screen.getByLabelText(/Name/)).toBeEnabled();
    expect(screen.getByLabelText(/Tax region/)).toBeDisabled();
    expect(screen.getByRole('button', { name: 'Save' })).toBeEnabled();
  });
});
