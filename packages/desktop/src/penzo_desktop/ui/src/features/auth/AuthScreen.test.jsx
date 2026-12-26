import { afterEach, describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import AuthScreen from './AuthScreen.jsx';
import { ADMIN, FAMILY, mockApi } from '../../test/mockApi.js';
import { chooseProfile } from '../../test/signIn.js';

afterEach(() => vi.unstubAllGlobals());

const type = (label, text) => userEvent.type(screen.getByLabelText(label), text);
const click = (name) => userEvent.click(screen.getByRole('button', { name }));

async function fillNewFamily(repeat = 'password123456') {
  await screen.findByRole('heading', { name: 'Create a family' });
  await type('Family name', 'Smith');
  await type('Your name', 'Asha');
  await type('Your date of birth', '1990-05-17');
  await type('New password', 'password123456');
  await type('Repeat the new password', repeat);
  await click('Create');
}

describe('AuthScreen', () => {
  it('creates a family and continues only once the recovery key is typed back', async () => {
    mockApi({
      'GET /api/v1/families': [],
      'POST /api/v1/families': { family: FAMILY, recovery_key: 'AAAA-BBBB' },
      'POST /api/v1/families/recovery-key/check': (body) => ({
        valid: body.recovery_key === 'AAAA-BBBB',
      }),
    });
    const { container } = render(<AuthScreen onSignedIn={() => {}} />);
    await fillNewFamily();
    expect(await screen.findByText('AAAA-BBBB')).toBeInTheDocument();
    expect(await axe(container)).toHaveNoViolations();

    await type('Type the recovery key', 'wrong');
    await click('Continue');
    expect(await screen.findByRole('alert')).toHaveTextContent('does not match');

    await userEvent.clear(screen.getByLabelText('Type the recovery key'));
    await type('Type the recovery key', 'AAAA-BBBB');
    await click('Continue');
    expect(await screen.findByRole('status')).toHaveTextContent('Your family is ready');
  });

  it('swaps only the form for a new family, keeping the introduction', async () => {
    mockApi({ 'GET /api/v1/families': [FAMILY], 'GET /api/v1/families/f1/profiles': [ADMIN] });
    const { container } = render(<AuthScreen onSignedIn={() => {}} />);
    const intro = await screen.findByRole('region', { name: /in one private place/ });
    await click('New family');

    expect(screen.getByRole('heading', { name: 'Create a family' })).toBeInTheDocument();
    expect(intro).toBeInTheDocument();
    expect(await axe(container)).toHaveNoViolations();
  });

  it('refuses passwords that differ', async () => {
    const calls = mockApi({ 'GET /api/v1/families': [] });
    render(<AuthScreen onSignedIn={() => {}} />);
    await fillNewFamily('password1234567');

    expect(await screen.findByRole('alert')).toHaveTextContent('do not match');
    expect(calls.map(([key]) => key)).not.toContain('POST /api/v1/families');
  });

  it('shows why sign in failed', async () => {
    mockApi({
      'GET /api/v1/families': [FAMILY],
      'GET /api/v1/families/f1/profiles': [ADMIN],
      'POST /api/v1/families/login': { status: 401, detail: 'Wrong family name or password.' },
    });
    render(<AuthScreen onSignedIn={() => {}} />);
    await chooseProfile();
    await type('Password', 'nope');
    await click('Log in');

    expect(await screen.findByRole('alert')).toHaveTextContent('Wrong family name or password');
  });

  it('resets a password with the recovery key', async () => {
    const calls = mockApi({
      'GET /api/v1/families': [FAMILY],
      'POST /api/v1/families/recover': null,
    });
    render(<AuthScreen onSignedIn={() => {}} />);
    await userEvent.click(await screen.findByRole('button', { name: 'Forgot password?' }));
    expect(screen.getByRole('region', { name: /in one private place/ })).toBeInTheDocument();
    await type('Family name', 'Smith');
    await type('Recovery key', 'AAAA');
    await type('New password', 'password123456');
    await type('Repeat the new password', 'password123456');
    await click('Reset');

    expect(await screen.findByRole('status')).toHaveTextContent('Password reset');
    expect(calls).toContainEqual([
      'POST /api/v1/families/recover',
      { name: 'Smith', recovery_key: 'AAAA', new_password: 'password123456' },
    ]);
  });
});
