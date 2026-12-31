import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import RulesScreen from './RulesScreen.jsx';
import { mockApi } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

const session = { is_admin: false, profile_id: 'p1' };
const api = () =>
  mockApi({
    'GET /api/v1/categories/plan': { custom_limit: null, subcategory_limit: null },
    'GET /api/v1/merchants/plan': { custom_limit: null },
    'GET /api/v1/categories': [],
    'GET /api/v1/merchants': [],
    'GET /api/v1/merchant-types': [],
    'GET /api/v1/addons/ui': { items: [] },
  });

describe('the categorisation rules page', () => {
  it('offers Pro when the add-on is missing', async () => {
    api();
    render(<RulesScreen session={session} onBack={() => {}} />);
    expect(await screen.findByText(/write your own rules/)).toBeTruthy();
  });

  it('always has a way back to the categories', async () => {
    api();
    const onBack = vi.fn();
    render(<RulesScreen session={session} onBack={onBack} />);
    // The button is drawn again once the categories have loaded.
    await waitFor(async () => {
      await userEvent.click(screen.getByRole('button', { name: 'All categories' }));
      expect(onBack).toHaveBeenCalled();
    });
  });
});
