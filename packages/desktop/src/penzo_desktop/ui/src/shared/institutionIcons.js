// The icon for each kind of bank or company.
const ICONS = new Map([
  ['bank', 'bank'],
  ['building_society', 'house'],
  ['company', 'building'],
]);

export const kindIcon = (kind) => ICONS.get(kind) ?? 'bank';
