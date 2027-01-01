import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { StrictMode } from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { MissingMonths } from './MissingMonths.jsx';

function answer({ mode = 'warn', closed = [] } = {}) {
  const fetched = vi.fn(async (url) => {
    if (String(url).includes('get_closed_months'))
      return Response.json({ available: true, result: closed });
    if (String(url).includes('set_closed_months'))
      return Response.json({ available: true, result: null });
    return Response.json({ mode, missing: ['2026-11'] });
  });
  vi.stubGlobal('fetch', fetched);
  return fetched;
}

const view = () =>
  render(
    <StrictMode>
      <MissingMonths accountId="a1" canChange />
    </StrictMode>,
  );

afterEach(() => vi.unstubAllGlobals());

describe('the missing months bar', () => {
  it('closes when only warning, and remembers it', async () => {
    const fetched = answer();
    const { container } = view();
    expect(await screen.findByText('November 2026')).toBeInTheDocument();
    expect(await axe(container)).toHaveNoViolations();
    await userEvent.click(screen.getByRole('button', { name: 'Dismiss' }));
    expect(screen.queryByText('November 2026')).not.toBeInTheDocument();
    expect(fetched.mock.calls.some(([url]) => String(url).includes('set_closed_months'))).toBe(
      true,
    );
  });

  it('cannot be closed when tracking', async () => {
    answer({ mode: 'track', closed: ['2026-11'] });
    view();
    expect(
      await screen.findByRole('button', { name: 'Nothing to import for November 2026' }),
    ).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Dismiss' })).not.toBeInTheDocument();
  });
});
