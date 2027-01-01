// What the accounts screen tests share: an account, the room on the plan and a way to show it.
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import AccountsScreen from '../features/accounts/AccountsScreen.jsx';
import { mockApi } from './mockApi.js';

export const ACCOUNT = {
  id: 'a1',
  name: 'Main',
  institution: 'Acme',
  type: 'current',
  currency: 'GBP',
  closed_at: null,
  read_only: false,
};
export const ROOM = {
  current: false,
  savings: true,
  credit: true,
  cash: true,
  wallet: true,
  other: true,
};

export const click = async (name) => userEvent.click(await screen.findByRole('button', { name }));
export const show = (accounts = [ACCOUNT], room = ROOM, extra = {}) => {
  const calls = mockApi({
    'GET /api/v1/accounts?include_closed=true': accounts,
    'GET /api/v1/accounts/availability': room,
    'GET /api/v1/accounts/identifier-rules': { identifiers: {}, countries: {} },
    'GET /api/v1/currencies': ['GBP', 'INR'],
    'GET /api/v1/countries': ['GB', 'IN', 'US'],
    'GET /api/v1/institutions': [],
    ...extra,
  });
  return { calls, ...render(<AccountsScreen session={{ tax_region: 'UK' }} />) };
};
