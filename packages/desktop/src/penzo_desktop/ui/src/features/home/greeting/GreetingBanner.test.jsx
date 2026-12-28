import { render, screen } from '@testing-library/react';
import { afterEach, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import GreetingBanner from './GreetingBanner.jsx';

afterEach(() => vi.useRealTimers());

it('greets with the family line and a hidden picture, accessibly', async () => {
  vi.useFakeTimers({ now: new Date(2026, 11, 25, 9), toFake: ['Date'] });
  const { container } = render(<GreetingBanner name="Alex">The Demo Family</GreetingBanner>);
  expect(screen.getByRole('heading', { name: 'Merry Christmas, Alex' })).toBeInTheDocument();
  expect(screen.getByText('The Demo Family')).toBeInTheDocument();
  expect(container.querySelector('svg').getAttribute('aria-hidden')).toBe('true');
  expect(await axe(container)).toHaveNoViolations();
});
