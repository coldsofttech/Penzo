import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, it, vi } from 'vitest';
import { HomeContext } from '../HomeContext.js';
import NotificationsWidget from './NotificationsWidget.jsx';

const account = { id: 'a', name: 'Main', balance_minor: null, read_only: false };

vi.mock('../../../api/accounts/index.js', () => ({
  listAccounts: () => Promise.resolve([account]),
}));
vi.mock('../../../api/feed/index.js', () => ({
  foundFeed: () => feed,
  subscribeFeed: () => () => {},
}));
const feed = { profiles: [], release_version: '9.0.0' };

const notices = [
  { id: '1', title: 'Pen is waiting', text: 'Added by you', action: { view: 'pending' } },
  { id: '2', title: 'Old news', text: '', resolved: true },
];

const show = (admin, links) =>
  render(
    <HomeContext value={{ notices, ...links }}>
      <NotificationsWidget admin={admin} settings={{ size: 'tall' }} onChange={() => {}} />
    </HomeContext>,
  );

it('lists open notices, updates and warnings, each opening its page', async () => {
  const links = { onOpen: vi.fn(), onRead: vi.fn() };
  show(true, links);
  await userEvent.click(await screen.findByRole('button', { name: /Pen is waiting/ }));
  expect(links.onRead).toHaveBeenCalledWith('1');
  expect(links.onOpen).toHaveBeenLastCalledWith('pending');
  await userEvent.click(screen.getByRole('button', { name: /Penzo 9.0.0/ }));
  expect(links.onOpen).toHaveBeenLastCalledWith('updates');
  await userEvent.click(screen.getByRole('button', { name: /Main has no opening balance/ }));
  expect(links.onOpen).toHaveBeenLastCalledWith('accounts');
  expect(screen.queryByText('Old news')).toBeNull();
});

it('keeps updates to the admin', async () => {
  show(false, {});
  await screen.findByRole('button', { name: /Main has no opening balance/ });
  expect(screen.queryByRole('button', { name: /Penzo 9.0.0/ })).toBeNull();
});

it('lists no more than the chosen number', async () => {
  render(
    <HomeContext value={{ notices }}>
      <NotificationsWidget admin settings={{ size: 'tall', count: 1 }} onChange={() => {}} />
    </HomeContext>,
  );
  await screen.findByRole('button', { name: /Pen is waiting/ });
  expect(screen.queryByRole('button', { name: /Penzo 9.0.0/ })).toBeNull();
});
