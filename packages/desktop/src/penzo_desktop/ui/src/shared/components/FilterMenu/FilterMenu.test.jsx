import { describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import FilterMenu from './FilterMenu.jsx';

const OPTIONS = [
  { value: '', label: 'Any' },
  { value: 'in', label: 'Money in' },
];

describe('FilterMenu', () => {
  it('opens a sub-menu with the right arrow and closes it with the left', async () => {
    const user = userEvent.setup();
    const onChange = vi.fn();
    const { container } = render(
      <FilterMenu
        groups={[['direction', 'Direction', OPTIONS]]}
        filters={{ direction: '' }}
        onChange={onChange}
      />,
      { reactStrictMode: true },
    );
    await user.click(screen.getByRole('button', { name: 'Filters' }));
    await user.keyboard('{ArrowDown}{ArrowRight}');
    expect(screen.getByRole('radio', { name: 'Any' })).toHaveFocus();
    expect(await axe(container)).toHaveNoViolations();
    await user.keyboard('{ArrowRight}{ArrowLeft}');
    expect(screen.queryByRole('radio')).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'Direction' })).toHaveFocus();
    expect(onChange).not.toHaveBeenCalled();
  });

  it('picks the focused value with Enter', async () => {
    const user = userEvent.setup();
    const onChange = vi.fn();
    render(
      <FilterMenu
        groups={[['direction', 'Direction', OPTIONS]]}
        filters={{ direction: '' }}
        onChange={onChange}
      />,
      { reactStrictMode: true },
    );
    await user.click(screen.getByRole('button', { name: 'Filters' }));
    await user.keyboard('{ArrowDown}{ArrowRight}{ArrowDown}{Enter}');
    expect(onChange).toHaveBeenCalledExactlyOnceWith('direction', 'in');
  });
});
