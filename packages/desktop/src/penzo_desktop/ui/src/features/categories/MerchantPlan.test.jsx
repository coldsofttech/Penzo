import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it } from 'vitest';
import { mockApi } from '../../test/mockApi.js';
import MerchantsScreen from './MerchantsScreen.jsx';

const BOATYARD = { id: '1', name: 'Boatyard', category_id: null, shared: true, system: false };

describe('MerchantsScreen at the plan limit', () => {
  it('offers Pro instead of the form', async () => {
    mockApi({
      'GET /api/v1/categories': [],
      'GET /api/v1/categories/plan': { custom_limit: null, subcategory_limit: null },
      'GET /api/v1/merchants': [BOATYARD],
      'GET /api/v1/merchants/plan': { custom_limit: 1 },
      'GET /api/v1/merchant-types': [{ key: 'shop', name: 'Shop', available: true }],
    });
    render(<MerchantsScreen session={{ profile_id: 'me', is_admin: false }} />);

    await userEvent.click(await screen.findByRole('button', { name: /Add a merchant/ }));

    expect(screen.getByRole('alert')).toHaveTextContent('Another merchant to add?');
  });
});
