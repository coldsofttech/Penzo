import { describe, expect, it } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import Skeleton from './Skeleton.jsx';

describe('Skeleton', () => {
  it('announces loading and draws the asked number of shapes', async () => {
    const { container } = render(<Skeleton layout="rows" count={2} />);
    expect(screen.getByRole('status')).toHaveTextContent('Loading');
    expect(container.querySelectorAll('.skeleton-item')).toHaveLength(2);
    expect(await axe(container)).toHaveNoViolations();
  });
});
