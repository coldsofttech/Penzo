import { afterEach, describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import App from './App.jsx';
import { FAMILY, mockApi, signedInRoutes } from './test/mockApi.js';
import { signIn } from './test/signIn.js';

afterEach(() => vi.unstubAllGlobals());

const click = (name) => userEvent.click(screen.getByRole('button', { name }));

describe('App', () => {
  it('signs in, chooses a profile and locks', async () => {
    const calls = mockApi(signedInRoutes());
    render(<App />);
    await signIn();
    await click('Asha');
    expect(screen.getByText(/Hello, Asha/)).toBeInTheDocument();

    await click('Lock');

    expect(await screen.findByRole('button', { name: 'Unlock' })).toBeInTheDocument();
    expect(calls.map(([key]) => key)).toContain('DELETE /api/v1/session');
  });

  it('returns to sign in when the server has locked the family', async () => {
    mockApi({
      ...signedInRoutes(),
      'GET /api/v1/avatars': { status: 401, detail: 'Unlock a family first.', challenge: 'Bearer' },
    });
    render(<App />);
    await userEvent.type(await screen.findByLabelText('Password'), 'password123456');
    await click('Unlock');

    expect(await screen.findByRole('button', { name: 'Unlock' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Lock' })).not.toBeInTheDocument();
  });

  it('shows the app version and changes the family region from settings', async () => {
    const calls = mockApi({
      ...signedInRoutes(),
      'PUT /api/v1/session/tax-region': null,
      'GET /api/v1/session': { family: FAMILY, read_only: false, tax_region: 'IN' },
      'POST /api/bridge/app_info': {
        available: true,
        result: { name: 'Penzo', version: '1.2.3' },
      },
    });
    render(<App />);
    await signIn();
    await click('Settings');
    await userEvent.selectOptions(screen.getByLabelText('Main tax region'), 'IN');
    expect(await screen.findByText('Saved.')).toBeInTheDocument();
    await click('About this app');

    expect(await screen.findByText('Penzo 1.2.3')).toBeInTheDocument();
    expect(calls).toContainEqual(['PUT /api/v1/session/tax-region', { tax_region: 'IN' }]);
  });

  it('has no accessibility violations on the picker and settings', async () => {
    mockApi(signedInRoutes());
    const { container } = render(<App />);
    await signIn();
    expect(await axe(container)).toHaveNoViolations();
    await click('Settings');
    expect(await axe(container)).toHaveNoViolations();
  });
});
