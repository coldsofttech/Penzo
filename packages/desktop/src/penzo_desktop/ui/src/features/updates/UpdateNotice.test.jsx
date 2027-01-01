import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import UpdateNotice from './UpdateNotice.jsx';
import * as api from '../../api/feed/index.js';

vi.mock('../../api/feed/index.js');
afterEach(() => vi.resetAllMocks());

const FEED = { configured: true, auto_check: true, profiles: [], release_version: null };
const NEWER = { ...FEED, profiles: [{ id: 'gb/monzo', name: 'Monzo', country: 'GB' }] };

describe('UpdateNotice', () => {
  it('offers what a check finds', async () => {
    api.getFeed.mockResolvedValue(FEED);
    api.checkFeed.mockResolvedValue(NEWER);
    const onOpen = vi.fn();
    render(<UpdateNotice admin onOpen={onOpen} />);
    expect(await screen.findByText('Bank profiles: Monzo (GB)')).toBeInTheDocument();
    await userEvent.click(screen.getByRole('button', { name: /Review/ }));
    expect(onOpen).toHaveBeenCalledWith('updates');
  });

  it('does not check when turned off', async () => {
    api.getFeed.mockResolvedValue({ ...FEED, auto_check: false });
    render(<UpdateNotice admin onOpen={() => {}} />);
    await vi.waitFor(() => expect(api.getFeed).toHaveBeenCalled());
    expect(api.checkFeed).not.toHaveBeenCalled();
  });
});
