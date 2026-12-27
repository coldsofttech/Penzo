import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ProfileForm from './ProfileForm.jsx';

afterEach(() => vi.unstubAllGlobals());

const show = (room) => {
  const onSave = vi.fn();
  render(<ProfileForm avatars={['bug']} room={room} onSave={onSave} />);
  return onSave;
};
const enterAdultAsJunior = async () => {
  await userEvent.type(screen.getByLabelText('Name'), 'Sam');
  await userEvent.click(screen.getByRole('combobox', { name: 'Type' }));
  await userEvent.click(screen.getByRole('option', { name: /Junior/ }));
  await userEvent.type(screen.getByLabelText('Date of birth'), '11/12/1991');
};
const click = (name) => userEvent.click(screen.getByRole('button', { name }));

describe('a date of birth that does not fit the type', () => {
  it('says why, does not save, and offers to switch', async () => {
    const onSave = show({ adult: true, junior: true });
    await enterAdultAsJunior();
    expect(screen.getByText(/A junior must be under 18/)).toBeInTheDocument();
    await click('Save');
    expect(onSave).not.toHaveBeenCalled();

    await click('Change to Adult');

    expect(screen.getByRole('combobox', { name: 'Type' })).toHaveTextContent('Adult');
    expect(screen.queryByText(/A junior must be under 18/)).not.toBeInTheDocument();
  });

  it('shows the Pro message when the other type is full', async () => {
    show({ adult: false, junior: true });
    await enterAdultAsJunior();
    await click('Change to Adult');

    expect(screen.getByText('Your family is growing!')).toBeInTheDocument();
  });
});
