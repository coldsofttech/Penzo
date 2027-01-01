// A recovery key is 32 letters and digits, written as 8 groups of 4.
const LENGTH = 32;
const GROUP = 4;

export const PLACEHOLDER = Array(LENGTH / GROUP)
  .fill('X'.repeat(GROUP))
  .join('-');

const clean = (text) =>
  text
    .toUpperCase()
    .replace(/[^A-Z0-9]/g, '')
    .slice(0, LENGTH);

/** The text as `XXXX-XXXX-…`, whatever spaces, dashes or capitals it came with. */
export const mask = (text) => (clean(text).match(/.{1,4}/g) ?? []).join('-');

/** Where the caret belongs in the masked text, given the text that was before it. */
export function caretAfter(before) {
  const count = clean(before).length;
  return count && count + Math.floor((count - 1) / GROUP);
}
