import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it } from 'vitest';
import { mockApi } from '../../test/mockApi.js';
import InstitutionsScreen from './InstitutionsScreen.jsx';

const MINE = { id: 'p1', name: 'Union', kind: 'bank', country: 'GB', custom: true };

describe('InstitutionsScreen at the plan limit', () => {
  it('shows the usage and offers Pro instead of the form', async () => {
    mockApi({
      'GET /api/v1/countries': ['GB'],
      'GET /api/v1/institutions': [MINE],
      'GET /api/v1/institutions/pending': [],
      'GET /api/v1/institutions/plan': { custom_limit: 1 },
    });
    render(<InstitutionsScreen session={{ profile_id: 'me', is_admin: true }} />);

    await userEvent.click(await screen.findByRole('button', { name: /Add a bank or company/ }));

    expect(screen.getByText(/1 of 1 added by you/)).toBeInTheDocument();
    expect(screen.getByRole('alert')).toHaveTextContent('Another bank or company to add?');
  });
});
