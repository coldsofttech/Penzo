import { afterEach, describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import InstitutionsScreen from './InstitutionsScreen.jsx';
import { mockApi } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

const shipped = (name) => ({ id: null, name, kind: 'bank', country: null, custom: false });
const MINE = { id: 'p1', name: 'Both', kind: 'bank', country: 'GB', custom: true };
const ALL = [MINE, shipped('Halifax'), shipped('Lloyds')];

const click = async (name) => userEvent.click(await screen.findByRole('button', { name }));
const show = (extra) => {
  const calls = mockApi({
    'GET /api/v1/countries': ['GB', 'IN', 'US'],
    'GET /api/v1/institutions': ALL,
    ...extra,
  });
  return { calls, ...render(<InstitutionsScreen />) };
};

describe('InstitutionsScreen', () => {
  it('lists only custom institutions and adds one', async () => {
    const { calls, container } = show({ 'POST /api/v1/institutions': MINE });
    await screen.findByText('Both');
    expect(screen.queryByText('Halifax')).toBeNull();
    expect(await axe(container)).toHaveNoViolations();

    await click('Add a bank or company');
    await userEvent.type(screen.getByLabelText('Name'), 'Union');
    await click('Save');

    expect(calls).toContainEqual([
      'POST /api/v1/institutions',
      { name: 'Union', kind: 'bank', country: null },
    ]);
  });

  it('splits an institution into two', async () => {
    const { calls } = show({ 'POST /api/v1/institutions/p1/split': null });
    await click('Split Both');
    await userEvent.selectOptions(screen.getByLabelText('Move accounts to'), 'second');
    await click('Split');

    expect(calls).toContainEqual([
      'POST /api/v1/institutions/p1/split',
      { into: ['Halifax', 'Lloyds'], default: 'Lloyds' },
    ]);
  });
});
