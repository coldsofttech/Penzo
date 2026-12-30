import { categoryOptions } from './options.js';

/** Where a removed category's transactions can go. The empty value is Uncategorised. */
export function removalChoices(item, categories) {
  const others = categories.filter(
    (each) =>
      each.type === item.type &&
      each.id !== item.id &&
      each.parent_id !== item.id &&
      !(each.system && each.name === 'Uncategorised') &&
      (each.shared || !item.shared),
  );
  return [{ value: '', label: 'Uncategorised' }, ...categoryOptions(others)];
}
