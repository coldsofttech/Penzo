import { act } from 'react';
import { screen } from '@testing-library/react';
import { expect, it } from 'vitest';

it.each([
  ['privacy', 'Privacy', () => import('./privacy.jsx')],
  ['terms', 'Terms', () => import('./terms.jsx')],
])('shows the %s page from its entry file', async (_, title, load) => {
  document.body.innerHTML = '<div id="root"></div>';
  await act(load);
  expect(screen.getByRole('heading', { level: 1, name: title })).toBeTruthy();
});
