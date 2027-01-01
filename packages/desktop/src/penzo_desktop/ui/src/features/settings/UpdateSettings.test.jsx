import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import UpdateSettings from './UpdateSettings.jsx';
import * as api from '../../api/feed/index.js';

vi.mock('../../api/feed/index.js');
afterEach(() => vi.resetAllMocks());

const FEED = { configured: true, auto_check: true, profiles: [], release_version: null };

describe('UpdateSettings', () => {
  it('shows a failed check in a banner that can be closed', async () => {
    api.getFeed.mockResolvedValue(FEED);
    api.checkFeed.mockRejectedValue(new Error('The update feed could not be reached.'));
    render(<UpdateSettings />);
    await userEvent.click(await screen.findByRole('button', { name: 'Check now' }));
    expect(screen.getByRole('alert')).toHaveTextContent('could not be reached');
    await userEvent.click(screen.getByRole('button', { name: 'Dismiss' }));
    expect(screen.queryByRole('alert')).not.toBeInTheDocument();
  });
});
