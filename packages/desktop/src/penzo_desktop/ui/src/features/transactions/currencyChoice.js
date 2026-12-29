import { currenciesOf } from '../../shared/currencies.js';

/**
 * The account to move money with, in the currency the other side is in: the one picked, else
 * the one sent when it holds it. An account's own other currency counts, to exchange.
 */
export function otherSide(target, currency, ownAccount, picked) {
  if (!target) return null;
  const held = currenciesOf(target).filter((code) => target.id !== ownAccount || code !== currency);
  const usual = held.includes(currency) ? currency : held[0];
  return { ...target, currency: held.includes(picked) ? picked : usual, choices: held };
}

/** The accounts money can move to or from: not itself, unless it holds another currency. */
export const counterparts = (accounts, ownAccount) =>
  accounts.filter((each) => each.id !== ownAccount || currenciesOf(each).length > 1);
