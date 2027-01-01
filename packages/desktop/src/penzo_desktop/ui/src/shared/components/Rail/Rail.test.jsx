import { describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import Rail from './Rail.jsx';

const rail = (props) =>
  render(
    <Rail
      view="home"
      admin
      theme="light"
      onView={() => {}}
      onLogout={() => {}}
      onToggleTheme={() => {}}
      onToggleExpanded={() => {}}
      {...props}
    />,
  );

describe('Rail', () => {
  it('shows icons only when collapsed', async () => {
    const onToggleExpanded = vi.fn();
    const { container } = rail({ expanded: false, onToggleExpanded });
    expect(screen.queryByText('Accounts')).not.toBeInTheDocument();
    expect(screen.queryByText('Penzo')).not.toBeInTheDocument();

    await userEvent.click(screen.getByRole('button', { name: 'Expand menu' }));

    expect(onToggleExpanded).toHaveBeenCalledOnce();
    expect(await axe(container)).toHaveNoViolations();
  });

  it('shows who is signed in at the bottom', async () => {
    const { container } = rail({ expanded: true, profile: { name: 'Alex', avatar: 'star' } });
    expect(screen.getByRole('button', { name: 'Account menu for Alex' })).toHaveTextContent('Alex');
    expect(await axe(container)).toHaveNoViolations();
  });

  it('opens the account menu from the avatar', async () => {
    const onView = vi.fn();
    const onLogout = vi.fn();
    const onToggleTheme = vi.fn();
    const { container } = rail({
      profile: { name: 'Alex', avatar: 'star' },
      onView,
      onLogout,
      onToggleTheme,
    });
    const avatar = screen.getByRole('button', { name: 'Account menu for Alex' });
    expect(screen.queryByRole('button', { name: 'Settings' })).not.toBeInTheDocument();

    await userEvent.click(avatar);
    expect(screen.getByText('Admin')).toBeInTheDocument();
    expect(await axe(container)).toHaveNoViolations();

    await userEvent.click(screen.getByRole('button', { name: 'Switch to dark theme' }));
    await userEvent.click(screen.getByRole('button', { name: 'Log out' }));
    await userEvent.click(screen.getByRole('button', { name: 'Settings' }));
    expect(onToggleTheme).toHaveBeenCalledOnce();
    expect(onLogout).toHaveBeenCalledOnce();
    expect(onView).toHaveBeenCalledWith('settings');
    expect(screen.queryByRole('button', { name: 'Log out' })).not.toBeInTheDocument();

    await userEvent.click(avatar);
    await userEvent.click(screen.getByRole('button', { name: 'My profile' }));
    expect(onView).toHaveBeenCalledWith('my-profile');
  });

  it('closes the account menu with Escape, back to the avatar', async () => {
    rail({ admin: false });
    const avatar = screen.getByRole('button', { name: 'Account menu' });
    await userEvent.click(avatar);
    expect(screen.getByText('Member')).toBeInTheDocument();

    await userEvent.keyboard('{Escape}');

    expect(avatar).toHaveAttribute('aria-expanded', 'false');
    expect(avatar).toHaveFocus();
  });

  it('offers to show or hide account details', async () => {
    const onToggleReveal = vi.fn();
    rail({ revealed: false, onToggleReveal });
    await userEvent.click(screen.getByRole('button', { name: 'Show account details' }));
    expect(onToggleReveal).toHaveBeenCalledOnce();
  });

  it('groups the pages, with headings only when expanded', () => {
    rail({ expanded: false });
    const groups = screen.getAllByRole('group').map((each) => each.getAttribute('aria-label'));
    expect(groups).toEqual(['Money', 'Manage', 'Family']);
    expect(screen.queryByText('Family')).not.toBeInTheDocument();
  });

  it('leaves the family pages out for a member', () => {
    rail({ admin: false });
    expect(screen.queryByRole('group', { name: 'Family' })).not.toBeInTheDocument();
    expect(screen.queryByRole('button', { name: 'Profiles' })).not.toBeInTheDocument();
  });

  it('shows names beside the icons when expanded', async () => {
    const { container } = rail({ expanded: true });
    for (const name of [
      'Penzo',
      'Money',
      'Manage',
      'Family',
      'Overview',
      'Accounts',
      'Banks & companies',
      'Merchants',
      'Profiles',
    ]) {
      expect(screen.getByText(name)).toBeInTheDocument();
    }
    expect(screen.getByRole('button', { name: 'Collapse menu' })).toBeInTheDocument();
    expect(await axe(container)).toHaveNoViolations();
  });
});
