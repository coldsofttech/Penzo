import { describe, expect, it, vi } from 'vitest';
import { render, screen, within } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import NotificationsScreen from './NotificationsScreen.jsx';
import { described } from './kinds.js';
import { dateTime } from './tableRows.js';

const told = (title, day, more) =>
  described({
    id: title,
    kind: 'approval',
    title,
    text: 'Added by you',
    created_at: `2026-03-${String(day).padStart(2, '0')}T10:30:00Z`,
    read: false,
    resolved: false,
    ...more,
  });

const show = (items, props) =>
  render(<NotificationsScreen items={items} unread={0} onRead={vi.fn()} {...props} />);

const names = () => screen.getAllByRole('rowheader').map((cell) => cell.textContent);

describe('NotificationsScreen', () => {
  it('shows when each was added', () => {
    show([told('Bank', 2)]);
    expect(screen.getByText(dateTime('2026-03-02T10:30:00Z'))).toBeTruthy();
  });

  it('pages a long list', async () => {
    show(Array.from({ length: 12 }, (_, at) => told(`Bank ${at + 1}`, at + 1)));
    expect(names()).toHaveLength(10);
    await userEvent.click(screen.getByRole('button', { name: 'Next page' }));
    expect(names()).toHaveLength(2);
  });

  it('keeps the given order until a column is picked', async () => {
    show([told('Zed', 1), told('Abbey', 2)]);
    expect(names()[0]).toContain('Zed');
    await userEvent.click(screen.getByRole('button', { name: 'Notification' }));
    expect(names()[0]).toContain('Abbey');
  });

  it('searches, and says when nothing matches', async () => {
    show([told('Zed', 1), told('Abbey', 2)]);
    const search = screen.getByRole('searchbox', { name: 'Search notifications' });
    await userEvent.type(search, 'abb');
    expect(names()).toHaveLength(1);
    await userEvent.type(search, 'zzz');
    expect(screen.queryByRole('table')).toBeNull();
    await userEvent.click(screen.getByRole('button', { name: 'Clear search and filters' }));
    expect(names()).toHaveLength(2);
  });

  it('marks one as read from its row', async () => {
    const onRead = vi.fn();
    show([told('Zed', 1)], { onRead });
    const row = screen.getByRole('row', { name: /Zed/ });
    await userEvent.click(within(row).getByRole('button', { name: 'Mark as read' }));
    expect(onRead).toHaveBeenCalledWith('Zed');
  });
});
