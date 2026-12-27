import { afterEach, describe, expect, it, vi } from 'vitest';
import { screen } from '@testing-library/react';
import { axe } from 'vitest-axe';
import { ACCOUNT, click, ROOM, show } from '../../test/accountsScreen.jsx';

afterEach(() => vi.unstubAllGlobals());

describe('closing and reopening an account', () => {
  it('closes only after confirming', async () => {
    const { calls } = show([ACCOUNT], ROOM, { 'POST /api/v1/accounts/a1/close': ACCOUNT });
    const closed = () => calls.some(([key]) => key === 'POST /api/v1/accounts/a1/close');
    await click('Actions for Main');
    await click('Close');
    expect(await axe(screen.getByRole('dialog'))).toHaveNoViolations();
    await click('Cancel');
    expect(screen.queryByRole('dialog')).not.toBeInTheDocument();
    expect(closed()).toBe(false);

    await click('Actions for Main');
    await click('Close');
    await click('Close account');
    expect(closed()).toBe(true);
  });

  it('offers closing instead of deleting', async () => {
    show([ACCOUNT], ROOM, {
      'GET /api/v1/accounts/a1/contents': { statements: 0, transactions: 0 },
    });
    await click('Actions for Main');
    await click('Delete');
    await click('Close account instead');
    expect(screen.getByRole('dialog', { name: 'Close Main' })).toBeInTheDocument();
  });

  it('reopens only after confirming', async () => {
    const closedAccount = { ...ACCOUNT, closed_at: '2026-01-01' };
    const { calls } = show([closedAccount], ROOM, {
      'POST /api/v1/accounts/a1/reopen': ACCOUNT,
    });
    const reopened = () => calls.some(([key]) => key === 'POST /api/v1/accounts/a1/reopen');
    await click('Actions for Main');
    await click('Reopen');
    await click('Cancel');
    expect(reopened()).toBe(false);

    await click('Actions for Main');
    await click('Reopen');
    await click('Reopen account');
    expect(reopened()).toBe(true);
  });
});
