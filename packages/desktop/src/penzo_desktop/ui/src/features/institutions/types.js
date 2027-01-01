export { kindIcon } from '../../shared/institutionIcons.js';

export const INSTITUTION_KINDS = [
  { value: 'bank', label: 'Bank' },
  { value: 'building_society', label: 'Building society' },
  { value: 'company', label: 'Company' },
];

const labelIn = (options, value) => options.find((option) => option.value === value)?.label;

export const kindLabel = (kind) => labelIn(INSTITUTION_KINDS, kind);

/** Who an institution comes from: shipped with Penzo, or added by the family. */
export const SOURCES = [
  { value: 'system', label: 'System' },
  { value: 'user', label: 'User' },
];

export const sourceOf = (institution) => (institution.custom ? 'user' : 'system');

export const sourceLabel = (institution) => labelIn(SOURCES, sourceOf(institution));
