import { canChange } from './options.js';

/** What the profile may do with a category, as entries of its actions menu. */
export function categoryActions(item, { admin, onAdd, onRename, onRemove }) {
  const actions = [];
  if (!item.parent_id) {
    actions.push({ label: 'Add a subcategory', icon: 'plus-lg', run: () => onAdd(item) });
  }
  if (canChange(item, admin)) {
    actions.push({ label: 'Rename', icon: 'pencil', run: () => onRename(item) });
    if (!item.system) {
      actions.push({ label: 'Remove', icon: 'trash', danger: true, run: () => onRemove(item) });
    }
  }
  return actions;
}
