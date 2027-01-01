import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ProfilesScreen from './ProfilesScreen.jsx';
import { mockApi, signedInRoutes } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

const show = (room) => {
  mockApi({ ...signedInRoutes(), 'GET /api/v1/profiles/availability': room });
  render(<ProfilesScreen session={{ profile_id: 'p0', is_admin: true, tax_region: 'UK' }} />);
};
const add = async () =>
  userEvent.click(await screen.findByRole('button', { name: /Add a profile/ }));

describe('profile limits', () => {
  it('shows the prompt instead of the form when every type is full', async () => {
    show({ adult: false, junior: false });
    await add();
    expect(screen.getByRole('alert')).toHaveTextContent('Your family is growing!');
    expect(screen.queryByLabelText('Name')).toBeNull();
  });

  it('marks a full type and does not let it be picked', async () => {
    show({ adult: true, junior: false });
    await add();
    await userEvent.click(screen.getByRole('combobox', { name: 'Type' }));
    await userEvent.click(screen.getByRole('option', { name: /Junior/ }));
    expect(screen.getByRole('alert')).toHaveTextContent('Your family is growing!');
    expect(screen.getByRole('combobox', { name: 'Type' })).toHaveTextContent('Adult');
    await userEvent.click(screen.getByRole('combobox', { name: 'Type' }));
    expect(screen.getByRole('option', { name: /Junior \(under 18\) ?PRO/ })).toBeInTheDocument();
  });
});
