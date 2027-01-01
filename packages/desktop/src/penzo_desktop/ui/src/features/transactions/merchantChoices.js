import { merchantTypeIcon, NO_TYPE_ICON } from '../../shared/merchantIcons.js';

/** The saved merchants, after "work it out" for a new transaction or "none" for an old one. */
export function merchantChoices(merchants, types, transaction, chosen) {
  const first = transaction
    ? { value: '', label: 'None', icon: 'dash-circle' }
    : { value: '', label: 'Auto-detect', icon: 'magic' };
  const saved = merchants.map((each) => ({
    value: each.name,
    label: each.name,
    icon: merchantTypeIcon(types, each.type),
  }));
  // A name typed here, or read from a statement, that is not saved.
  const own =
    chosen && !saved.some((each) => each.value === chosen)
      ? [{ value: chosen, label: chosen, icon: NO_TYPE_ICON }]
      : [];
  return [first, ...own, ...saved];
}
