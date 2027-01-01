import { afterEach, describe, expect, it, vi } from 'vitest';
import { fireEvent, renderHook } from '@testing-library/react';
import { useShortcuts } from './useShortcuts.js';

const press = (key, modifiers = {}) => fireEvent.keyDown(document, { key, ...modifiers });
const CTRL_SHIFT = { ctrlKey: true, shiftKey: true };

function setup(extra = {}) {
  const props = { actions: { theme: vi.fn(), back: vi.fn() }, onPage: vi.fn(), ...extra };
  renderHook(() => useShortcuts(props), { reactStrictMode: true });
  return props;
}

/** A control marked for a shortcut, inside `parent`. */
function marked(tag, id, parent = document.body) {
  const element = document.createElement(tag);
  element.dataset.shortcut = id;
  parent.append(element);
  return element;
}

describe('useShortcuts', () => {
  afterEach(() => {
    document.body.innerHTML = '';
  });

  it('opens a page and runs the app actions', () => {
    const { onPage, actions } = setup();
    press('T', CTRL_SHIFT);
    press('F1');
    press('t', { altKey: true });
    expect(onPage.mock.calls).toEqual([['transactions'], ['help']]);
    expect(actions.theme).toHaveBeenCalledOnce();
  });

  it('ignores pages the profile cannot open', () => {
    const { onPage } = setup({ admin: false, junior: true });
    press('P', CTRL_SHIFT);
    press('E', CTRL_SHIFT);
    expect(onPage).not.toHaveBeenCalled();
  });

  it('clicks the marked control, moving to it for search', () => {
    setup();
    const add = marked('button', 'add');
    const clicked = vi.fn();
    add.addEventListener('click', clicked);
    const search = marked('input', 'search');
    press('n', { ctrlKey: true });
    press('f', { ctrlKey: true });
    expect(clicked).toHaveBeenCalledOnce();
    expect(search).toHaveFocus();
  });

  it('leaves the key to the browser when the page has no control for it', () => {
    setup();
    expect(press('f', { ctrlKey: true })).toBe(true);
  });

  it('stays inside an open dialog', () => {
    const { onPage, actions } = setup();
    const behind = vi.fn();
    marked('button', 'save').addEventListener('click', behind);
    const dialog = document.createElement('dialog');
    dialog.setAttribute('open', '');
    document.body.append(dialog);
    const save = vi.fn();
    marked('button', 'save', dialog).addEventListener('click', save);
    press('s', { ctrlKey: true });
    press('H', CTRL_SHIFT);
    press('ArrowLeft', { altKey: true });
    expect(save).toHaveBeenCalledOnce();
    expect(behind).not.toHaveBeenCalled();
    expect(onPage).not.toHaveBeenCalled();
    expect(actions.back).not.toHaveBeenCalled();
  });

  it('does nothing before sign-in', () => {
    const { onPage } = setup({ actions: null });
    press('H', CTRL_SHIFT);
    expect(onPage).not.toHaveBeenCalled();
  });
});
