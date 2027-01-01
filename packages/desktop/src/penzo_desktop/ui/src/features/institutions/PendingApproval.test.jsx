import { afterEach, describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import InstitutionsScreen from './InstitutionsScreen.jsx';
import { mockApi } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

const PEN = { name: 'PEN', countries: ['GB'], profiles: ['Priya'], added_at: '2026-01-01' };

const click = async (name) => userEvent.click(await screen.findByRole('button', { name }));
const show = (initialTab = 'pending') => {
  const calls = mockApi({
    'GET /api/v1/countries': ['GB'],
    'GET /api/v1/institutions': [
      { id: null, name: 'Monzo', kind: 'bank', country: null, custom: false },
    ],
    'GET /api/v1/institutions/plan': { custom_limit: null },
    'GET /api/v1/institutions/pending': [PEN],
    'POST /api/v1/institutions/pending/approve': null,
    'POST /api/v1/institutions/pending/merge': null,
    'POST /api/v1/institutions/pending/dismiss': null,
  });
  const session = { profile_id: 'me', is_admin: true };
  return { calls, ...render(<InstitutionsScreen session={session} initialTab={initialTab} />) };
};

describe('Pending approval', () => {
  it('shows who added a name and approves it with its country', async () => {
    const { calls, container } = show();
    await screen.findByText('Added by Priya');
    expect(await axe(container)).toHaveNoViolations();

    await click('Approve PEN');
    await click('Company');
    expect(calls).toContainEqual([
      'POST /api/v1/institutions/pending/approve',
      { pending: 'PEN', name: 'PEN', kind: 'company', country: 'GB' },
    ]);
  });

  it('merges a name into a listed one', async () => {
    const { calls } = show();
    await click('Merge PEN');
    await userEvent.selectOptions(screen.getByLabelText('Merge into'), 'Monzo');
    await click('Merge');
    expect(calls).toContainEqual([
      'POST /api/v1/institutions/pending/merge',
      { pending: 'PEN', into: 'Monzo' },
    ]);
  });

  it('dismisses a name after confirming', async () => {
    const { calls } = show();
    await click('Dismiss PEN');
    await click('Dismiss name');
    expect(calls).toContainEqual(['POST /api/v1/institutions/pending/dismiss', { pending: 'PEN' }]);
  });

  it('is reached from the count in the header', async () => {
    show('all');
    await click(/approval pending/);
    expect(
      screen.getByRole('heading', { name: 'Banks & companies - Pending approval' }),
    ).toBeInTheDocument();
  });
});
