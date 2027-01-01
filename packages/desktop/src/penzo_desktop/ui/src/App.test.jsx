import { afterEach, describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import App from './App.jsx';
import { FAMILY, mockApi, signedInRoutes } from './test/mockApi.js';
import { chooseProfile, signIn } from './test/signIn.js';

afterEach(() => vi.unstubAllGlobals());

const click = (name) => userEvent.click(screen.getByRole('button', { name }));
/** Chooses an action from the drop-down behind the avatar. */
const fromAccountMenu = async (name) => {
  await click(/^Account menu/);
  await click(name);
};

describe('App', () => {
  it('logs in as a profile and logs out', async () => {
    const calls = mockApi(signedInRoutes());
    render(<App />);
    await signIn();
    expect(
      screen.getByRole('heading', { name: /^(Hello|Good|Happy|Merry)\b.*, Asha/ }),
    ).toBeInTheDocument();

    await fromAccountMenu('Log out');

    expect(await screen.findByRole('heading', { name: "Who's using Penzo?" })).toBeInTheDocument();
    expect(calls.map(([key]) => key)).toContain('DELETE /api/v1/session');
  });

  it('goes back to the list when the open page is chosen again', async () => {
    mockApi({
      ...signedInRoutes(),
      'GET /api/v1/accounts?include_closed=true&everyone=true': [],
      'GET /api/v1/accounts/availability': { current: true },
      'GET /api/v1/accounts/identifier-rules': { identifiers: {}, countries: {} },
      'GET /api/v1/currencies': ['GBP'],
      'GET /api/v1/countries': ['GB'],
      'GET /api/v1/institutions': [],
    });
    render(<App />);
    await signIn();
    await click('Accounts');
    await userEvent.click(await screen.findByRole('button', { name: 'Add an account' }));
    expect(screen.getByLabelText('Nickname')).toBeInTheDocument();

    await click('Accounts');

    expect(await screen.findByText('No accounts yet.')).toBeInTheDocument();
    expect(screen.queryByLabelText('Nickname')).not.toBeInTheDocument();
  });

  it('returns to sign in when the server has logged out the family', async () => {
    mockApi({
      ...signedInRoutes(),
      'GET /api/v1/profiles?include_archived=true': {
        status: 401,
        detail: 'Log in to a family first.',
        challenge: 'Bearer',
      },
    });
    render(<App />);
    await chooseProfile();
    await userEvent.type(screen.getByLabelText('Password'), 'password123456');
    await click('Log in');

    expect(await screen.findByRole('heading', { name: "Who's using Penzo?" })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Log out' })).not.toBeInTheDocument();
  });

  it('shows the app version and changes the family region from settings', async () => {
    const calls = mockApi({
      ...signedInRoutes(),
      'PUT /api/v1/session/tax-region': null,
      'GET /api/v1/license': { addons_installed: false, active: false, features: [] },
      'GET /api/v1/session': {
        family: FAMILY,
        read_only: false,
        tax_region: 'IN',
        profile_id: 'p1',
        is_admin: true,
        must_change_password: false,
      },
      'POST /api/bridge/app_info': {
        available: true,
        result: { name: 'Penzo', version: '1.2.3' },
      },
    });
    render(<App />);
    await signIn();
    await fromAccountMenu('Settings');
    await userEvent.selectOptions(screen.getByLabelText('Main tax region'), 'IN');
    expect(await screen.findByText('Saved.')).toBeInTheDocument();
    await click('About');

    expect(await screen.findByText('Version 1.2.3')).toBeInTheDocument();
    expect(calls).toContainEqual(['PUT /api/v1/session/tax-region', { tax_region: 'IN' }]);
  });

  it('makes a member replace a temporary password and hides admin functions', async () => {
    const routes = signedInRoutes();
    const unlocked = routes['POST /api/v1/families/login'];
    const calls = mockApi({
      ...routes,
      'POST /api/v1/families/login': { ...unlocked, is_admin: false, must_change_password: true },
      'POST /api/v1/session/password': null,
    });
    render(<App />);
    await chooseProfile();
    await userEvent.type(screen.getByLabelText('Password'), 'temporary-pass-1');
    await click('Log in');
    await userEvent.type(await screen.findByLabelText('Temporary password'), 'temporary-pass-1');
    await userEvent.type(screen.getByLabelText('New password'), 'new-password-12');
    await userEvent.type(screen.getByLabelText('Repeat the new password'), 'new-password-12');
    await click('Save');
    await screen.findByRole('heading', { name: /^(Hello|Good|Happy|Merry)\b.*, Asha/ });
    await fromAccountMenu('Settings');

    expect(screen.queryByLabelText('Main tax region')).not.toBeInTheDocument();
    expect(screen.queryByRole('form', { name: 'Replace the recovery key' })).toBeNull();
    expect(calls.map(([key]) => key)).toContain('POST /api/v1/session/password');
  });

  it('has no accessibility violations on home and settings', async () => {
    mockApi(signedInRoutes());
    const { container } = render(<App />);
    await signIn();
    expect(await axe(container)).toHaveNoViolations();
    await fromAccountMenu('Settings');
    expect(await axe(container)).toHaveNoViolations();
  });
});
