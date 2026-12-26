import { StrictMode } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import SignIn from './SignIn.jsx';
import { ADMIN, FAMILY, mockApi } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

function renderSignIn() {
  mockApi({ 'GET /api/v1/families/f1/profiles': [ADMIN] });
  return render(<SignIn families={[FAMILY]} onSignedIn={() => {}} />, { wrapper: StrictMode });
}

const tile = () => screen.findByRole('button', { name: /Asha/ });

describe('SignIn', () => {
  it('asks who is using Penzo before asking for a password', async () => {
    const { container } = renderSignIn();
    await tile();

    expect(screen.getByRole('heading', { name: "Who's using Penzo?" })).toBeInTheDocument();
    expect(screen.queryByLabelText('Password')).not.toBeInTheDocument();
    expect(await axe(container)).toHaveNoViolations();
  });

  it('takes the chosen profile to its password and back', async () => {
    const { container } = renderSignIn();
    await userEvent.click(await tile());

    expect(screen.getByLabelText('Password')).toHaveFocus();
    expect(await axe(container)).toHaveNoViolations();

    await userEvent.click(screen.getByRole('button', { name: 'Switch profile' }));

    expect(await tile()).toHaveFocus();
  });

  it.each([
    [3, false],
    [4, true],
  ])('shows %i profiles as rows: %s', async (count, rows) => {
    const profiles = Array.from({ length: count }, (_, i) => ({ ...ADMIN, id: `p${i}` }));
    mockApi({ 'GET /api/v1/families/f1/profiles': profiles });
    const { container } = render(<SignIn families={[FAMILY]} onSignedIn={() => {}} />, {
      wrapper: StrictMode,
    });

    expect(await screen.findAllByRole('button', { name: /Asha/ })).toHaveLength(count);
    expect(screen.getByRole('list', { name: 'Profiles' }).classList.contains('rows')).toBe(rows);
    expect(await axe(container)).toHaveNoViolations();
  });
});
