import { ordered, settingsFor, sizeOf } from './widgets.js';

export const COLUMNS = 3;
export const GAP = 14;
// How tall a row is taken to be until the widget is drawn.
const GUESS = 300;

const clamp = (column, columns) => Math.max(0, Math.min(column, COLUMNS - columns));
const overlap = (a, b) => a.column < b.column + b.columns && b.column < a.column + a.columns;

/**
 * Where each shown widget goes: in its column, as high as the ones before it allow.
 * One with no column yet takes the highest free place, leftmost first.
 */
export function arrange(saved, heights = {}) {
  const bottoms = Array(COLUMNS).fill(0);
  return ordered(saved)
    .filter(({ id }) => !settingsFor(saved, id).hidden)
    .map((widget) => {
      const { columns, rows } = sizeOf(widget, saved);
      const topAt = (column) => Math.max(...bottoms.slice(column, column + columns));
      const chosen = settingsFor(saved, widget.id).column;
      let column = 0;
      if (chosen === undefined) {
        for (let next = 1; next <= COLUMNS - columns; next += 1) {
          if (topAt(next) < topAt(column)) column = next;
        }
      } else column = clamp(chosen, columns);
      const top = topAt(column);
      const height = heights[widget.id] || rows * GUESS;
      bottoms.fill(top + height + GAP, column, column + columns);
      return { ...widget, columns, rows, column, top, height };
    });
}

// The layout to save: every shown widget keeps its column, so none of them jumps later.
function pinned(saved, items) {
  const next = { ...saved };
  for (const { id, column } of items) next[id] = { ...saved[id], column };
  const names = items.map((item) => item.id);
  const rest = ordered(saved).map((widget) => widget.id);
  next.order = [...names, ...rest.filter((id) => !names.includes(id))];
  return next;
}

/** `id` dropped at a column and a height on the page. */
export function dropped(saved, items, id, column, y) {
  const item = items.find((each) => each.id === id);
  const moved = { ...item, column: clamp(column, item.columns) };
  const others = items.filter((each) => each !== item);
  const at = others.findIndex((each) => overlap(each, moved) && each.top + each.height / 2 > y);
  others.splice(at < 0 ? others.length : at, 0, moved);
  return pinned(saved, others);
}

/** `id` moved by an arrow key: across a column, or past its neighbour above or below. */
export function stepped(saved, items, id, key) {
  const at = items.findIndex((each) => each.id === id);
  const item = items[at];
  if (key === 'ArrowLeft' || key === 'ArrowRight') {
    const column = clamp(item.column + (key === 'ArrowLeft' ? -1 : 1), item.columns);
    return pinned(saved, items.with(at, { ...item, column }));
  }
  const up = key === 'ArrowUp';
  const near = (up ? items.slice(0, at).reverse() : items.slice(at + 1)).find((each) =>
    overlap(each, item),
  );
  if (!near) return saved;
  const others = items.filter((each) => each !== item);
  others.splice(others.indexOf(near) + (up ? 0 : 1), 0, item);
  return pinned(saved, others);
}
