import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import LogSettings from './LogSettings.jsx';
import { mockApi } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

describe('LogSettings', () => {
  it('shows the saved settings, even a number that is not offered', async () => {
    mockApi({ 'GET /api/v1/log-settings': { mode: 'errors', keep_days: 21, max_mb: 50 } });
    render(<LogSettings />);
    await waitFor(() => expect(screen.getByText('Errors only')).toBeInTheDocument());
    expect(screen.getByText('21 days')).toBeInTheDocument();
    expect(screen.getByText('50 MB')).toBeInTheDocument();
  });
});
