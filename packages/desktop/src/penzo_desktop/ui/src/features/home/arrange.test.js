import { expect, it } from 'vitest';
import { arrange, dropped, stepped } from './arrange.js';

const spot = (items, id) => {
  const { column, top } = items.find((item) => item.id === id);
  return [column, top];
};
const saved = { order: ['balance', 'money_in', 'spending', 'money_out', 'recent'] };

it('lets a widget be dropped into the space under another', () => {
  const items = arrange(saved);
  const next = arrange(dropped(saved, items, 'money_out', 1, 150));
  expect(spot(next, 'money_out')).toEqual([1, 114]);
  expect(spot(next, 'spending')).toEqual([2, 0]);
  expect(spot(next, 'recent')).toEqual([0, 314]);
});

it('moves a widget across columns with the arrow keys', () => {
  const next = stepped(saved, arrange(saved), 'spending', 'ArrowLeft');
  expect(next.spending.column).toBe(1);
  expect(next.order).toHaveLength(5);
});
