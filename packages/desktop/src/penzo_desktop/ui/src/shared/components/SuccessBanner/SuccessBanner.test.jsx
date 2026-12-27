import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { axe } from 'vitest-axe';
import SuccessBanner from './SuccessBanner.jsx';

describe('SuccessBanner', () => {
  it('announces the message and can be closed', async () => {
    const onClose = vi.fn();
    const { container } = render(<SuccessBanner message="Saved." onClose={onClose} />);

    expect(screen.getByRole('status')).toHaveTextContent('Saved.');
    expect((await axe(container)).violations).toEqual([]);
    await userEvent.click(screen.getByRole('button', { name: 'Dismiss' }));
    expect(onClose).toHaveBeenCalled();
  });

  it('shows nothing without a message', () => {
    const { container } = render(<SuccessBanner message="" />);

    expect(container).toBeEmptyDOMElement();
  });
});
