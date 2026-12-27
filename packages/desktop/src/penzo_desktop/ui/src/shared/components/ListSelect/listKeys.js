const MOVES = new Map([
  ['ArrowDown', (index, last) => Math.min(index + 1, last)],
  ['ArrowUp', (index) => Math.max(index - 1, 0)],
  ['Home', () => 0],
  ['End', (index, last) => last],
]);

/** Where `key` takes the highlight in a list of `count` options, or undefined for other keys. */
export const moveIn = (key, index, count) => MOVES.get(key)?.(index, count - 1);
