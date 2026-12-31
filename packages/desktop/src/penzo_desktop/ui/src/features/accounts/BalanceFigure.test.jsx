import { render, screen } from '@testing-library/react';
import { describe, expect, it } from 'vitest';
import { axe } from 'vitest-axe';
import { show } from '../../shared/components/DateField/dates.js';
import { BalanceFigure } from './BalanceFigure.jsx';

const FIGURE = { minor: 500, label: 'Balance', amount: '£5.00' };

describe('a balance figure', () => {
  it('says the date the balance stands at', async () => {
    const { container } = render(<BalanceFigure figure={FIGURE} date="2026-11-30" />);
    expect(screen.getByText(`as at ${show('2026-11-30')}`)).toBeInTheDocument();
    expect(await axe(container)).toHaveNoViolations();
  });

  it('leaves the date out when there is none', () => {
    render(<BalanceFigure figure={FIGURE} />);
    expect(screen.queryByText(/as at/)).not.toBeInTheDocument();
  });
});
