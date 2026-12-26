export const INSTITUTION_KINDS = [
  { value: 'bank', label: 'Bank' },
  { value: 'building_society', label: 'Building society' },
  { value: 'company', label: 'Company' },
];

const labelIn = (options, value) => options.find((option) => option.value === value)?.label;

export const kindLabel = (kind) => labelIn(INSTITUTION_KINDS, kind);
