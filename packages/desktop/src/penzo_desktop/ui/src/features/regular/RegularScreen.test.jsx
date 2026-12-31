import { cleanup, render, screen } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import RegularScreen from './RegularScreen.jsx';

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

it('says what Pro adds where the add-on is not there', async () => {
  vi.stubGlobal(
    'fetch',
    vi.fn(async () => Response.json({ items: [] })),
  );

  render(<RegularScreen onBack={() => {}} />);

  expect(await screen.findByText('Never miss a regular payment')).toBeTruthy();
});
