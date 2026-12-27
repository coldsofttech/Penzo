import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ProfileForm from './ProfileForm.jsx';

afterEach(() => vi.unstubAllGlobals());

const RILEY = { id: 'p3', name: 'Riley', type: 'junior', date_of_birth: '2000-01-13' };
const click = async (name) => userEvent.click(await screen.findByRole('button', { name }));

const show = (room) => {
  const onSave = vi.fn();
  render(<ProfileForm profile={RILEY} avatars={['bug']} room={room} onSave={onSave} />);
  return onSave;
};

describe('saving a junior who is now 18', () => {
  it('says Pro is needed when both adult places are taken', async () => {
    const onSave = show({ adult: false, junior: true });
    await click('Save');

    expect(screen.getByText(/already has 2 adults/)).toBeInTheDocument();
    expect(onSave).not.toHaveBeenCalled();
  });

  it('asks before making them an adult', async () => {
    const onSave = show({ adult: true, junior: true });
    await click('Save');
    expect(onSave).not.toHaveBeenCalled();

    await click('Make adult');

    expect(onSave).toHaveBeenCalledWith(expect.objectContaining({ become_adult: true }));
  });
});
