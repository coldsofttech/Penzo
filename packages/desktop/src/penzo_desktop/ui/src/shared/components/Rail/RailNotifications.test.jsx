import { describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import RailNotifications from './RailNotifications.jsx';

const items = Array.from({ length: 6 }, (_, i) => ({
  id: String(i),
  title: `Name ${i}`,
  text: 'Added by Priya',
  action: { view: 'pending' },
}));

describe('RailNotifications', () => {
  it('leaves out what has been dealt with', async () => {
    render(<RailNotifications items={[{ ...items[0], resolved: true }]} />);
    await userEvent.click(screen.getByRole('button', { name: 'Notifications' }));
    expect(screen.queryByText('Name 0')).toBeNull();
    expect(screen.getByText('You’re all caught up')).toBeInTheDocument();
  });

  it('shows the latest five and leads to the rest', async () => {
    const onOpen = vi.fn();
    render(<RailNotifications items={items} unread={6} onOpen={onOpen} />);
    await userEvent.click(screen.getByRole('button', { name: 'Notifications (6 unread)' }));
    expect(screen.getByText('Name 4')).toBeInTheDocument();
    expect(screen.queryByText('Name 5')).toBeNull();

    await userEvent.click(screen.getByRole('button', { name: 'See more' }));
    expect(onOpen).toHaveBeenCalledWith('notifications');
  });
});
