import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { axe } from 'vitest-axe';
import NoMatches from './NoMatches.jsx';

describe('NoMatches', () => {
  it('offers to show every account again', async () => {
    const onClear = vi.fn();
    const { container } = render(<NoMatches total={3} onClear={onClear} />);
    expect(screen.getByRole('status')).toHaveTextContent('All 3 of your accounts are hidden.');
    await userEvent.click(screen.getByRole('button', { name: 'Show all accounts' }));
    expect(onClear).toHaveBeenCalled();
    expect(await axe(container)).toHaveNoViolations();
  });
});
