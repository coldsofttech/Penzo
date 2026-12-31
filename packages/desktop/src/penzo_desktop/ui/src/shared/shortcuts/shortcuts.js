import shortcuts from '../../config/shortcuts.json';

/** `event.key` names for the keys shown differently. */
const NAMED = new Map([
  ['←', 'ArrowLeft'],
  ['→', 'ArrowRight'],
  ['Ctrl', 'Control'],
]);
const name = (part) => NAMED.get(part) ?? part;

/** Whether a key press is exactly this shortcut, modifiers included. */
function pressed({ keys }, event) {
  const key = name(keys[keys.length - 1]).toLowerCase();
  // Alt can change the character typed, so a letter is also matched by its physical key.
  const same = event.key.toLowerCase() === key || event.code === `Key${key.toUpperCase()}`;
  return (
    same &&
    event.ctrlKey === keys.includes('Ctrl') &&
    event.shiftKey === keys.includes('Shift') &&
    event.altKey === keys.includes('Alt')
  );
}

/** The shortcut a key press is for, leaving out those the controls handle themselves. */
export const shortcutFor = (event) =>
  shortcuts.find((item) => !item.native && pressed(item, event));

/** The label of a shortcut, such as `Ctrl+Shift+H`, or nothing for an unknown id. */
export const keysFor = (id) => shortcuts.find((item) => item.id === id)?.keys.join('+');

/** What a control needs to be run by its shortcut and to announce it. */
export function shortcutProps(id) {
  const found = shortcuts.find((item) => item.id === id);
  return {
    'data-shortcut': id,
    'aria-keyshortcuts': found.keys.map(name).join('+'),
  };
}

export { shortcuts };
