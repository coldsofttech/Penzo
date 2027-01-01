import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { useState } from 'react';
import { axe } from 'vitest-axe';
import { describe, expect, it } from 'vitest';
import { GuideMenu } from './GuideMenu.jsx';

const TOPICS = [
  { id: 'accounts', title: 'Accounts', section: 'Money', parts: [{ body: 'Add a bank.' }] },
  { id: 'shortcuts', title: 'Keyboard shortcuts', section: 'Reference', parts: [] },
];

function Menu() {
  const [selected, setSelected] = useState('shortcuts');
  return <GuideMenu topics={TOPICS} selected={selected} onSelect={setSelected} />;
}

const topic = (name) => screen.getByRole('button', { name });

describe('GuideMenu', () => {
  it('has no accessibility violations', async () => {
    const { container } = render(<Menu />);
    expect((await axe(container)).violations).toEqual([]);
  });

  it('clears the search and returns to the search box', async () => {
    const user = userEvent.setup();
    render(<Menu />);
    const search = screen.getByRole('searchbox', { name: 'Search help' });
    expect(screen.queryByRole('button', { name: 'Clear search' })).toBeNull();
    await user.type(search, 'bank');
    expect(screen.queryByRole('button', { name: 'Keyboard shortcuts' })).toBeNull();
    await user.click(topic('Clear search'));
    expect(search.value).toBe('');
    expect(document.activeElement).toBe(search);
    expect(topic('Keyboard shortcuts')).toBeTruthy();
  });

  it('moves between topics with the arrow keys', async () => {
    const user = userEvent.setup();
    render(<Menu />);
    await user.click(screen.getByRole('searchbox'));
    await user.keyboard('{ArrowDown}');
    expect(document.activeElement).toBe(topic('Accounts'));
    await user.keyboard('{ArrowDown}');
    expect(topic('Keyboard shortcuts').getAttribute('aria-current')).toBe('page');
    await user.keyboard('{ArrowUp}');
    expect(topic('Accounts').getAttribute('aria-current')).toBe('page');
  });
});
