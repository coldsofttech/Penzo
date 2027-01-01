import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it } from 'vitest';
import { mockApi } from '../../test/mockApi.js';
import MerchantsScreen from './MerchantsScreen.jsx';

const STALL = { id: '1', name: 'Corner stall', added_by: 'Sam', added_at: '2026-12-27T10:00:00Z' };

describe('MerchantsScreen approvals', () => {
  it('lets the admin open what is waiting, and go back', async () => {
    mockApi({
      'GET /api/v1/categories': [],
      'GET /api/v1/categories/plan': { custom_limit: null, subcategory_limit: null },
      'GET /api/v1/categories/pending': [],
      'GET /api/v1/merchants': [],
      'GET /api/v1/merchants/plan': { custom_limit: null },
      'GET /api/v1/merchants/pending': [STALL],
      'GET /api/v1/category-rules/pending': [],
      'GET /api/v1/merchant-types': [],
    });
    render(<MerchantsScreen session={{ profile_id: 'me', is_admin: true }} />);

    await userEvent.click(await screen.findByRole('button', { name: /approval pending/ }));

    expect(screen.getByText('Corner stall')).toBeInTheDocument();
    await userEvent.click(screen.getByRole('button', { name: /All merchants/ }));
    expect(screen.getByRole('button', { name: /Add a merchant/ })).toBeInTheDocument();
  });
});
