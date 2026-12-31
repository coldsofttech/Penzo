import { describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { HelpSettings } from './HelpSettings.jsx';

vi.mock('../../shared/components/AddonSlot/useAddon.js', () => ({ useAddon: () => null }));

describe('HelpSettings', () => {
  it('lists the shortcuts, leaving out Pro ones without their add-on', async () => {
    const { container } = render(<HelpSettings />, { reactStrictMode: true });
    const row = screen.getByText('Transactions').closest('tr');
    expect(row).toHaveTextContent('Ctrl + Shift + T');
    expect(screen.queryByText('Remote access')).not.toBeInTheDocument();
    expect(await axe(container)).toHaveNoViolations();
  });

  it('sorts by the header picked, reversing on a second click', async () => {
    const user = userEvent.setup();
    render(<HelpSettings />, { reactStrictMode: true });
    const header = screen.getByRole('columnheader', { name: 'Action' });
    const actions = () =>
      screen
        .getAllByRole('row')
        .slice(1)
        .map((row) => row.querySelector('strong').textContent);
    await user.click(screen.getByRole('button', { name: 'Action' }));
    const ascending = actions();
    expect(header).toHaveAttribute('aria-sort', 'ascending');
    expect(ascending).toEqual([...ascending].sort((a, b) => a.localeCompare(b)));
    await user.click(screen.getByRole('button', { name: 'Action' }));
    expect(header).toHaveAttribute('aria-sort', 'descending');
    expect(actions()).toEqual([...ascending].reverse());
  });
});
