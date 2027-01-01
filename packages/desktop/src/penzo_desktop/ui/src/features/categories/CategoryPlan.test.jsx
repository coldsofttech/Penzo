import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { describe, expect, it } from 'vitest';
import { mockApi } from '../../test/mockApi.js';
import CategoriesScreen from './CategoriesScreen.jsx';

const BOATS = {
  id: '1',
  name: 'Boats',
  type: 'spend',
  parent_id: null,
  system: false,
  shared: true,
  custom: true,
};

describe('CategoriesScreen at the plan limit', () => {
  it('offers Pro instead of the form', async () => {
    mockApi({
      'GET /api/v1/categories': [BOATS],
      'GET /api/v1/categories/plan': { custom_limit: 1, subcategory_limit: 5 },
      'GET /api/v1/merchants/plan': { custom_limit: null },
      'GET /api/v1/merchant-types': [{ key: 'shop', name: 'Shop', available: true }],
      'GET /api/v1/merchants': [],
      'GET /api/v1/category-rules': [],
      'GET /api/v1/accounts?include_closed=true': [],
    });
    render(<CategoriesScreen session={{ profile_id: 'me', is_admin: false }} />);

    await userEvent.click(await screen.findByRole('button', { name: /Add a category/ }));

    expect(screen.getByRole('alert')).toHaveTextContent('Sorting your spending more finely?');
  });
});
