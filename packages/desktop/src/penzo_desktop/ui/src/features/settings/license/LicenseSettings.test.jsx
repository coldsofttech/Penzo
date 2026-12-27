import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import LicenseSettings from './LicenseSettings.jsx';
import { mockApi } from '../../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

const FREE = {
  addons_installed: true,
  active: false,
  type: null,
  status: null,
  detail: '',
  expires: null,
  features: [{ id: 'families', name: 'Families', unlocked: false }],
};
const TRIAL = {
  ...FREE,
  active: true,
  type: 'trial',
  status: 'ok',
  features: [{ id: 'families', name: 'Families', unlocked: true }],
};

describe('LicenseSettings', () => {
  it('says when no add-ons are installed', async () => {
    mockApi({ 'GET /api/v1/license': { ...FREE, addons_installed: false, features: [] } });
    render(<LicenseSettings />);
    expect(await screen.findByText(/No add-ons are installed/)).toBeInTheDocument();
  });

  it('activates a license from a file', async () => {
    const calls = mockApi({ 'GET /api/v1/license': FREE, 'PUT /api/v1/license': TRIAL });
    render(<LicenseSettings />);
    const file = new File(['the-key\n'], 'penzo.lic');
    file.text = async () => 'the-key\n';
    await userEvent.upload(await screen.findByLabelText('Or choose a license file'), file);
    await userEvent.click(screen.getByRole('button', { name: 'Activate' }));

    expect(await screen.findByText('Trial license active.')).toBeInTheDocument();
    expect(screen.getByText('Families: unlocked')).toBeInTheDocument();
    expect(calls).toContainEqual(['PUT /api/v1/license', { key: 'the-key' }]);
  });

  it('prepares a trial request', async () => {
    mockApi({
      'GET /api/v1/license': FREE,
      'POST /api/v1/license/request': {
        email: 'ask@example.com',
        subject: 'Trial request',
        message: 'Device ID: abc',
      },
    });
    render(<LicenseSettings />);
    await userEvent.click(await screen.findByRole('button', { name: 'Request a trial' }));

    expect(await screen.findByText('ask@example.com')).toBeInTheDocument();
    expect(screen.getByText(/Device ID: abc/)).toBeInTheDocument();
  });
});
