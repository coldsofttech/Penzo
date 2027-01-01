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
    'GET /api/v1/institutions/plan': { custom_limit: null },
    'GET /api/v1/institutions/pending': [],
    ...extra,
  });
  return {
    calls,
    ...render(<InstitutionsScreen session={{ profile_id: 'me', is_admin: true }} />),
  };
};

describe('InstitutionsScreen', () => {
  it('lists system and user institutions, and adds one', async () => {
    const { calls, container } = show({ 'POST /api/v1/institutions': MINE });
    await screen.findByText('Both');
    expect(screen.getByRole('button', { name: 'Halifax' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Actions for Halifax' })).toBeNull();
    expect(await axe(container)).toHaveNoViolations();

    await click('Add a bank or company');
    await userEvent.type(screen.getByLabelText('Name'), 'Union');
    await click('Add bank or company');

    expect(calls).toContainEqual([
      'POST /api/v1/institutions',
      { name: 'Union', kind: 'bank', country: null },
    ]);
  });

  it('shows a system one without any way to change it', async () => {
    show();
    await click('Halifax');
    expect(screen.getByLabelText('Name')).toBeDisabled();
    expect(screen.queryByRole('button', { name: 'Edit' })).toBeNull();
  });

  it('views one from its row, and filters the list by name', async () => {
    show();
    await click('Both');
    expect(screen.getByLabelText('Name')).toBeDisabled();
    await click('Edit');
    await click('Cancel');

    await userEvent.type(screen.getByLabelText('Search banks and companies'), 'zzz');
    await click('Show all');
    expect(screen.getByRole('button', { name: 'Both' })).toBeInTheDocument();
  });

  it('shows ten to a page until another size is picked', async () => {
    const many = Array.from({ length: 12 }, (_, i) => shipped(`Bank ${i + 10}`));
    show({ 'GET /api/v1/institutions': many });
    await screen.findByText('1–10 of 12');
    await click('Next page');
    expect(screen.getByRole('button', { name: 'Bank 21' })).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Bank 10' })).toBeNull();

    await userEvent.selectOptions(screen.getByLabelText('Per page'), '25');
    expect(screen.getByText('1–12 of 12')).toBeInTheDocument();
  });

  it('deletes only once the name is typed', async () => {
    const { calls } = show({ 'DELETE /api/v1/institutions/p1': null });
    await click('Actions for Both');
    await click('Delete');
    const confirm = screen.getByRole('button', { name: 'Delete bank or company' });
    expect(confirm).toBeDisabled();

    await userEvent.type(screen.getByRole('textbox', { name: /Both/ }), 'Both');
    await userEvent.click(confirm);
    expect(calls.map(([request]) => request)).toContain('DELETE /api/v1/institutions/p1');
  });

  it('lets other profiles look, and change nothing', async () => {
    const calls = mockApi({
      'GET /api/v1/countries': ['GB'],
      'GET /api/v1/institutions': ALL,
      'GET /api/v1/institutions/plan': { custom_limit: null },
    });
    render(<InstitutionsScreen session={{ profile_id: 'sam', is_admin: false }} />);
    await screen.findByRole('button', { name: 'Both' });
    expect(screen.queryByRole('button', { name: 'Add a bank or company' })).toBeNull();
    expect(screen.queryByRole('button', { name: 'Actions for Both' })).toBeNull();

    await click('Both');
    for (const name of ['Edit', 'Save', 'Cancel']) {
      expect(screen.queryByRole('button', { name })).toBeNull();
    }
    expect(calls.map(([request]) => request)).not.toContain('GET /api/v1/institutions/pending');
  });
});
