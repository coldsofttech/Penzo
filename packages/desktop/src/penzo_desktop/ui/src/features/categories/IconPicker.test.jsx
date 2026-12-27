import { afterEach, describe, expect, it, vi } from 'vitest';
import { axe } from 'vitest-axe';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import IconPicker from './IconPicker.jsx';
import { mockApi } from '../../test/mockApi.js';

afterEach(() => vi.unstubAllGlobals());

const icon = (name, tags, locked = false) => ({
  name,
  categories: [],
  tags,
  premium: locked,
  locked,
});
const option = (name) => screen.queryByRole('option', { name: new RegExp(`^${name}`) });

describe('IconPicker', () => {
  it('says Pro adds more only when no Pro icons are listed', async () => {
    mockApi({ 'GET /api/v1/icons': [icon('gift', ['present'])] });
    render(<IconPicker value="tag" onChange={vi.fn()} />);
    await userEvent.click(screen.getByRole('combobox', { name: 'Icon' }));
    expect(await screen.findByText('Pro adds more icons.')).toBeTruthy();
  });

  it('searches by word and picks only unlocked icons', async () => {
    mockApi({
      'GET /api/v1/icons': [
        icon('basket', ['shopping']),
        icon('bag', ['shopping'], true),
        icon('gift', ['present']),
      ],
    });
    const onChange = vi.fn();
    const { container } = render(<IconPicker value="tag" onChange={onChange} />);
    const box = screen.getByRole('combobox', { name: 'Icon' });
    expect(option('gift')).toBeNull();
    await userEvent.click(box);
    await screen.findByRole('option', { name: /^gift/ });
    await userEvent.type(box, 'shopping');
    expect(option('gift')).toBeNull();
    await userEvent.click(option('bag'));
    expect(onChange).not.toHaveBeenCalled();
    expect(await axe(container)).toHaveNoViolations();
    await userEvent.click(option('basket'));
    expect(onChange).toHaveBeenCalledWith('basket');
    expect(box.getAttribute('aria-expanded')).toBe('false');
    await userEvent.type(box, 'present{Enter}');
    expect(onChange).toHaveBeenLastCalledWith('gift');
    await userEvent.type(box, 'hasd');
    expect(screen.getByRole('status').textContent).toContain('No icons match “hasd”');
    expect(await axe(container)).toHaveNoViolations();
    await userEvent.keyboard('{Escape}');
    expect(box.getAttribute('aria-expanded')).toBe('false');
  });
});
