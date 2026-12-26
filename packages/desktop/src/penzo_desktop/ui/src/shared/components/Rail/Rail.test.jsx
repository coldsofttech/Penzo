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
    expect(screen.getByRole('group', { name: 'Signed in as Alex' })).toHaveTextContent('Alex');
    expect(await axe(container)).toHaveNoViolations();
  });

  it('offers to show or hide account details', async () => {
    const onToggleReveal = vi.fn();
    rail({ revealed: false, onToggleReveal });
    await userEvent.click(screen.getByRole('button', { name: 'Show account details' }));
    expect(onToggleReveal).toHaveBeenCalledOnce();
  });

  it('groups the pages, with headings only when expanded', () => {
    rail({ expanded: false });
    expect(screen.getByRole('group', { name: 'Money' })).toBeInTheDocument();
    expect(screen.queryByText('Family')).not.toBeInTheDocument();
  });

  it('shows names beside the icons when expanded', async () => {
    const { container } = rail({ expanded: true });
    for (const name of [
      'Penzo',
      'Money',
      'Family',
      'Overview',
      'Accounts',
      'Banks & companies',
      'Profiles',
      'Dark theme',
    ]) {
      expect(screen.getByText(name)).toBeInTheDocument();
    }
    expect(screen.getByRole('button', { name: 'Collapse menu' })).toBeInTheDocument();
    expect(await axe(container)).toHaveNoViolations();
  });
});
