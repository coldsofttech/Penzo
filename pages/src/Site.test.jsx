import { afterEach, expect, it } from 'vitest';
import * as matchers from 'vitest-axe/matchers';
import { cleanup, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { axe } from 'vitest-axe';
import Home from './Home.jsx';
import Layout from './Layout.jsx';
import Privacy from './PrivacyPage.jsx';
import Terms from './TermsPage.jsx';

expect.extend(matchers);

afterEach(() => {
  cleanup();
  localStorage.clear();
});

const show = (page) => render(<Layout>{page}</Layout>);

it.each([
  ['home', <Home key="home" />],
  ['privacy', <Privacy key="privacy" />],
  ['terms', <Terms key="terms" />],
])('has an accessible %s page', async (_, page) => {
  const { container } = show(page);
  expect(await axe(container)).toHaveNoViolations();
});

it('compares the plans without marking one as yours', () => {
  show(<Home />);
  expect(screen.getAllByRole('table')).toHaveLength(4);
  expect(screen.queryByText('Your plan')).toBeNull();
  expect(screen.getByRole('row', { name: /Category icons/ }).textContent).toContain('41');
});

it('switches the theme and remembers it', async () => {
  show(<Home />);
  await userEvent.click(screen.getByRole('button', { name: 'Use the dark theme' }));
  expect(document.documentElement.dataset.theme).toBe('dark');
  expect(localStorage.getItem('penzo-site-theme')).toBe('dark');
  const shot = screen.getByRole('img', { name: /^Home:/ });
  expect(shot.getAttribute('src')).toBe('./screenshots/home-dark.png');
});
