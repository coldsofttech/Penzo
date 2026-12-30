import { afterEach, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import RemoteScreen from './RemoteScreen.jsx';
import { mockApi } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

it('offers Pro without the add-on', async () => {
  mockApi({ 'GET /api/v1/addons/ui': { items: [] } });
  render(<RemoteScreen onBack={() => {}} />);
  expect(await screen.findByText('Use Penzo from your phone?')).toBeInTheDocument();
});
