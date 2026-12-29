import { countryLabel } from '../../shared/countries.js';
import { currenciesOf } from '../../shared/currencies.js';
import { detailFields, shownDetails, storedNumbers } from './details.js';
import { accountFigure } from './opening.js';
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
  const { balance_minor: balance, net_minor: net, type, currency } = account;
  const figure = accountFigure(balance, net, type, currency);
  return {
    account,
    figure,
    shownNumbers,
    codes: shownNumbers.code,
    values: {
      name: account.name,
      owner: account.owner ?? '',
      institution: account.institution ?? '',
      country: countryLabel(account.country) ?? '',
      type: typeLabel(account.type),
      currency: currenciesOf(account).join(' · '),
      // Signed, so it sorts by value.
      balance: figure?.minor ?? '',
      number: joined(shownNumbers.number),
      code: joined(shownNumbers.code),
      card: joined(shownNumbers.card),
      email: joined(shownNumbers.email),
      // Year first, so it sorts as text.
      added: account.created_at?.slice(0, 10) ?? '',
    },
  };
}
