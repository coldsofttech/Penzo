import { describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import CrashScreen from './CrashScreen.jsx';

describe('CrashScreen', () => {
  it('shows the logo and what happened, and offers a reload', async () => {
    const onReload = vi.fn();
    const { container } = render(<CrashScreen onReload={onReload} />);
    expect(screen.getByRole('img', { name: 'Penzo' })).toBeInTheDocument();
    expect(screen.getByRole('alert')).toHaveTextContent('Something went wrong');

    await userEvent.click(screen.getByRole('button', { name: 'Reload Penzo' }));

    expect(onReload).toHaveBeenCalledOnce();
    expect(await axe(container)).toHaveNoViolations();
  });
});
