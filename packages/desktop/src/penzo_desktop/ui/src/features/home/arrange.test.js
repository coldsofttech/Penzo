import { expect, it } from 'vitest';
import { arrange, dropped, stepped } from './arrange.js';

const spot = (items, id) => {
  const { column, top } = items.find((item) => item.id === id);
  return [column, top];
};
const heights = { balance: 100, money: 100, money_2: 100, recent: 300, spending: 460 };
const saved = {
  order: ['balance', 'money', 'spending', 'money_2', 'recent'],
  balance: { size: 'square' },
  money_2: { hidden: false },
};

it('lets a widget be dropped into the space under another', () => {
  const items = arrange(saved, heights);
  const next = arrange(dropped(saved, items, 'money_2', 1, 150), heights);
  expect(spot(next, 'money_2')).toEqual([1, 114]);
  expect(spot(next, 'spending')).toEqual([2, 0]);
  expect(spot(next, 'recent')).toEqual([0, 228]);
});

it('moves a widget across columns with the arrow keys', () => {
  const next = stepped(saved, arrange(saved, heights), 'spending', 'ArrowLeft');
  expect(next.spending.column).toBe(1);
  expect(next.order).toHaveLength(15);
});
