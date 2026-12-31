import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { HomeContext } from '../HomeContext.js';
import MissingWidget from './MissingWidget.jsx';

vi.mock('../useAccounts.js', () => ({
  useAccounts: () => ({ accounts: [{ id: 'a1', name: 'Everyday' }], error: '' }),
}));

function answer({ mode = 'warn', closed = [], missing = ['2026-11'] } = {}) {
  const fetched = vi.fn(async (url) => {
    if (String(url).includes('get_closed_months'))
      return Response.json({ available: true, result: closed });
    if (String(url).includes('set_closed_months'))
      return Response.json({ available: true, result: null });
    if (String(url).includes('dismiss-month')) return Response.json({ mode, missing: [] });
    const accounts = missing.length ? [{ account_id: 'a1', missing }] : [];
    return Response.json({ mode, accounts });
  });
  vi.stubGlobal('fetch', fetched);
  return fetched;
}

const onOpen = vi.fn();
const view = () =>
  render(
    <HomeContext value={{ onOpen }}>
      <MissingWidget settings={{ size: 'medium' }} onChange={() => {}} />
    </HomeContext>,
  );

afterEach(() => vi.unstubAllGlobals());

describe('the missing statements widget', () => {
  it('names each account with its months and opens Accounts', async () => {
    answer();
    const { container } = view();
    expect(await screen.findByText('November 2026')).toBeInTheDocument();
    expect(await axe(container)).toHaveNoViolations();
    await userEvent.click(screen.getByRole('button', { name: /^Everyday/ }));
    expect(onOpen).toHaveBeenCalledWith('accounts');
    await userEvent.click(screen.getByRole('button', { name: 'Dismiss Everyday' }));
    expect(screen.getByText('No missing statements.')).toBeInTheDocument();
  });

  it('marks a month as nothing to import when tracking', async () => {
    answer({ mode: 'track' });
    view();
    await userEvent.click(
      await screen.findByRole('button', {
        name: 'Nothing to import for Everyday in November 2026',
      }),
    );
    expect(await screen.findByText('No missing statements.')).toBeInTheDocument();
  });

  it('says when it is turned off', async () => {
    answer({ mode: 'off', missing: [] });
    view();
    expect(await screen.findByText('Turned off in Settings.')).toBeInTheDocument();
  });
});
