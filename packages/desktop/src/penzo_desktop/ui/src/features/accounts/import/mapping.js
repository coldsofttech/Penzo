// Comparing and tidying column mappings.
import { typeLabel } from '../types.js';
import { FORMAT_FIELDS } from '../../../shared/statementFormats.js';

export const isSplit = (mapping) => Boolean(mapping?.debit || mapping?.credit);

/** The mapping without the fields its way of holding amounts does not use. */
export function cleanMapping(mapping, split) {
  const unused = split ? ['amount', 'invert', 'flag', 'credit_values'] : ['debit', 'credit'];
  return Object.fromEntries(
    Object.entries(mapping).filter(
      ([field, value]) => !unused.includes(field) && value !== '' && value !== null,
    ),
  );
}

/** Whether two mappings read a file the same way. */
export const sameMapping = (one, two) =>
  Boolean(one && two) &&
  FORMAT_FIELDS.every((field) => (one[field] || null) === (two[field] || null)) &&
  Boolean(one.invert) === Boolean(two.invert);

/** The first format set up with these headings. */
export const matchingFormat = (formats, columns) =>
  formats.find(
    (format) =>
      format.columns.length === columns.length &&
      format.columns.every((name, index) => name === columns[index]),
  );

/** Whether the date, description and an amount all have a column. */
export const isComplete = (mapping) =>
  Boolean(mapping.date && mapping.description) &&
  Boolean(mapping.amount || mapping.debit || mapping.credit);

/**
 * The name suggested for a new format: bank, account type and file type. An account without a
 * bank goes by its own name, and "Any bank" or "Any account type" is left out.
 */
export function defaultName(account, { institution, account_type }, fileType = 'csv') {
  const bank = institution ?? (account.institution ? '' : account.name);
  return [bank, typeLabel(account_type), fileType.toUpperCase()]
    .filter(Boolean)
    .join(' ')
    .slice(0, 60);
}
