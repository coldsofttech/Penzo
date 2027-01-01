import { createAccount, setAccountCurrencies, updateAccount } from '../../api/accounts/index.js';
import { exponentOf, toText } from '../../shared/money.js';
import { openingChanges } from './opening.js';

/** The other currencies as the form edits them. */
export const heldText = (account) =>
  (account?.other_currencies ?? []).map((each) => ({
    currency: each.currency,
    amount:
      each.opening_balance_minor === null
        ? ''
        : toText(
            each.opening_balance_minor * (account.type === 'credit' ? -1 : 1),
            exponentOf(each.currency),
          ),
    date: each.opening_date ?? '',
  }));

/** What to send, or null when nothing changed. Throws what needs fixing. */
export function heldChanges(held, type, account, main) {
  if (JSON.stringify(held) === JSON.stringify(heldText(account))) return null;
  // The main currency may have been changed to one that was also chosen here.
  return held
    .filter((each) => each.currency !== main)
    .map(({ currency, amount, date }) => ({
      currency,
      ...openingChanges(amount, date, type, currency),
    }));
}

/** Add or change an account, then its other currencies when those changed. */
export async function saveAccount(account, { other_currencies: held, ...details }) {
  const saved = account ? await updateAccount(account.id, details) : await createAccount(details);
  if (held) await setAccountCurrencies(saved.id, held);
}
