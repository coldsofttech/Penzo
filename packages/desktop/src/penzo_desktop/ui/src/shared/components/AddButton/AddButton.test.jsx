import { describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { AddButton } from './AddButton.jsx';

describe('AddButton', () => {
  it('adds on click and announces its shortcut', async () => {
    const onClick = vi.fn();
    const { container } = render(<AddButton onClick={onClick}>Add a thing</AddButton>);
    const button = screen.getByRole('button', { name: 'Add a thing' });
    expect(button).toHaveAttribute('aria-keyshortcuts', 'Control+N');
    await userEvent.click(button);
    expect(onClick).toHaveBeenCalledOnce();
    expect(await axe(container)).toHaveNoViolations();
  });
});
