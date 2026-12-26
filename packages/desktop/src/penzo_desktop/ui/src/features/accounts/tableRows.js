import { countryLabel } from '../../shared/countries.js';
import { detailFields, shownDetails, storedNumbers } from './details.js';
import { typeLabel } from './types.js';

// Which column each stored number is shown in.
const COLUMN_OF = new Map([
  ['account_number', 'number'],
  ['sort_code', 'code'],
  ['ifsc', 'code'],
  ['routing_number', 'code'],
  ['card_ending', 'card'],
  ['email', 'email'],
]);

const joined = (details) => details.map((detail) => detail.text).join(' ');

/**
 * An account as the table shows it. Sorting uses these shown values, so the order never gives
 * away a hidden number.
 */
export function tableRow(account, revealed) {
  const fields = detailFields(account.type, account.country);
  const details = shownDetails(fields, storedNumbers(account), revealed, true);
  const shownNumbers = Object.fromEntries(
    ['number', 'code', 'card', 'email'].map((column) => [
      column,
      details.filter((detail) => COLUMN_OF.get(detail.name) === column),
    ]),
  );
  return {
    account,
    shownNumbers,
    codes: shownNumbers.code,
    values: {
      name: account.name,
      institution: account.institution ?? '',
      country: countryLabel(account.country) ?? '',
      type: typeLabel(account.type),
      currency: account.currency,
      number: joined(shownNumbers.number),
      code: joined(shownNumbers.code),
      card: joined(shownNumbers.card),
      email: joined(shownNumbers.email),
      // Year first, so it sorts as text.
      added: account.created_at?.slice(0, 10) ?? '',
    },
  };
}

const compare = (first, second) => first.localeCompare(second, undefined, { numeric: true });

/** The rows ordered by one column, empty values last and ties by name. */
export function sortRows(rows, { column, descending }) {
  const direction = descending ? -1 : 1;
  return [...rows].sort((first, second) => {
    const a = Reflect.get(first.values, column);
    const b = Reflect.get(second.values, column);
    if (!a !== !b) return a ? -1 : 1;
    return direction * compare(a, b) || compare(first.values.name, second.values.name);
  });
}
