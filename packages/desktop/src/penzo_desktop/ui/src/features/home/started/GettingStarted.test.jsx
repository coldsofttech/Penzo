import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { getGettingStarted } from '../../../api/home/index.js';
import { HomeContext } from '../HomeContext.js';
import GettingStarted from './GettingStarted.jsx';

vi.mock('../../../api/home/index.js', () => ({ getGettingStarted: vi.fn() }));

const show = (onOpen = () => {}, admin = true) =>
  render(
    <HomeContext value={{ onOpen }}>
      <GettingStarted admin={admin} />
    </HomeContext>,
  );

it('ticks what is done and links each step to its page', async () => {
  getGettingStarted.mockResolvedValue({
    finished: false,
    steps: [
      { key: 'profiles', done: false },
      { key: 'account', done: true },
    ],
  });
  const onOpen = vi.fn();
  show(onOpen);
  expect(await screen.findByText('1 of 2 done')).toBeTruthy();
  expect(screen.getByRole('button', { name: /Add an account\s*\(done\)/ })).toBeTruthy();
  await userEvent.click(screen.getByRole('button', { name: /Set up profiles/ }));
  expect(onOpen).toHaveBeenLastCalledWith('profiles');
});

it('lists every main page with what it is for, and opens it', async () => {
  getGettingStarted.mockResolvedValue({ finished: false, steps: [] });
  const onOpen = vi.fn();
  const { container } = show(onOpen);
  const pages = await screen.findByRole('navigation', { name: 'Main pages' });
  expect([...pages.querySelectorAll('strong')].map((name) => name.textContent)).toEqual([
    'Profiles',
    'Accounts',
    'Transactions',
    'Merchants',
    'Banks & companies',
    'Categories',
  ]);
  await userEvent.click(screen.getByRole('button', { name: /Merchants.*paid to/ }));
  expect(onOpen).toHaveBeenLastCalledWith('merchants');
  expect((await axe(container)).violations).toEqual([]);
});

it('leaves out the profiles page for anyone but the admin', async () => {
  getGettingStarted.mockResolvedValue({ finished: false, steps: [] });
  show(() => {}, false);
  await screen.findByRole('button', { name: /Accounts/ });
  expect(screen.queryByRole('button', { name: /Profiles/ })).toBeNull();
});

it('says when the steps cannot be read', async () => {
  getGettingStarted.mockRejectedValue(new Error('No connection'));
  show();
  expect(await screen.findByText('No connection')).toBeTruthy();
});

it('is not there once finished', async () => {
  getGettingStarted.mockResolvedValue({ finished: true, steps: [] });
  const { container } = show();
  await waitFor(() => expect(getGettingStarted).toHaveBeenCalled());
  expect(container.firstChild).toBeNull();
});
