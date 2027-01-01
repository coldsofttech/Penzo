import { afterEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import ProfileDialogs from './ProfileDialogs.jsx';

afterEach(() => vi.unstubAllGlobals());

const RILEY = { id: 'p3', name: 'Riley', type: 'junior', archived_at: '2026-01-01' };

describe('profile errors', () => {
  it('shows Pro instead of restoring over the limit', () => {
    render(
      <ProfileDialogs asking={{ kind: 'archive', profile: RILEY }} room={{ junior: false }} />,
    );

    expect(screen.getByRole('dialog', { name: 'Penzo Pro' })).toHaveTextContent(
      'Your family is growing!',
    );
  });

  it('can close an error', async () => {
    const onClose = vi.fn();
    render(<ErrorBanner message="It failed." onClose={onClose} />);

    await userEvent.click(screen.getByRole('button', { name: 'Dismiss' }));

    expect(onClose).toHaveBeenCalled();
  });
});
