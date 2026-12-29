import { exponentOf, toMinor, toText } from '../../shared/money.js';
import { fxDetails } from './fx.js';
import { isHiddenLink } from './transfer.js';

/** The currency of a transfer's other side. */
const theirCurrency = (transaction, accounts) =>
  transaction.transfer_currency ??
  accounts.find((each) => each.id === transaction.transfer_account_id)?.currency;

/** The other side's amount, as typed. It is only shown when the currencies differ. */
function received(transaction, accounts) {
  const { transfer_amount_minor: minor } = transaction;
  const currency = theirCurrency(transaction, accounts);
  return minor && currency ? toText(Math.abs(minor), exponentOf(currency)) : '';
}

/** The fee, as typed. It is in the currency of the side that sends. */
function feeText(transaction, accounts) {
  const { amount_minor: minor, currency, transfer_fee_minor: fee } = transaction;
  const from = minor < 0 ? currency : theirCurrency(transaction, accounts);
  return fee && from ? toText(fee, exponentOf(from)) : '';
}

/** What to do about the other side. Nothing is sent when it stays as it is. */
function linkDetails(values, transaction, other) {
  const before = transaction?.transfer_account_id ?? null;
  const chosen = values.transfer && other ? other.id : null;
  if (values.transfer && isHiddenLink(transaction)) return {};
  const details = {};
  const moved =
    chosen && transaction?.transfer_currency && other.currency !== transaction.transfer_currency;
  if (chosen !== before || moved || (!chosen && transaction?.transfer_id)) {
    details.transfer_account_id = chosen;
  }
  if (chosen && other.other_currencies?.length) details.transfer_currency = other.currency;
  if (chosen && values.currency !== other.currency) {
    Object.assign(details, fxDetails(values, values.currency, other));
  }
  return details;
}

/** What the form starts with: the transaction's values, or today's money out. */
export function startValues(transaction, accounts, today) {
  if (!transaction) {
    return {
      account_id: accounts[0]?.id ?? '',
      direction: 'out',
      date: today,
      amount: '',
      description: '',
      merchant: '',
      category_id: '',
      note: '',
      transfer_account_id: '',
      received: '',
      fee: '',
      rate: '',
      own_currency: '',
      their_currency: '',
    };
  }
  const { amount_minor: minor, currency } = transaction;
  return {
    account_id: transaction.account_id,
    direction: minor > 0 ? 'in' : 'out',
    date: transaction.date,
    amount: toText(Math.abs(minor), exponentOf(currency)),
    description: transaction.description,
    merchant: transaction.merchant ?? '',
    category_id: transaction.category_id,
    note: transaction.note ?? '',
    transfer_account_id: transaction.transfer_account_id ?? '',
    received: received(transaction, accounts),
    fee: feeText(transaction, accounts),
    rate: '',
    own_currency: currency,
    their_currency: transaction.transfer_currency ?? '',
  };
}

/** A statement's wording for an imported transaction, or null when there is none to keep. */
export function originalDescription(transaction) {
  if (!transaction?.imported) return null;
  return transaction.original_description ?? transaction.description;
}

/** What to send, or a thrown reason. An imported date and amount are left out: they are locked. */
export function toDetails(values, currency, transaction, transfer = false, other = null) {
  const { account_id, direction, date, amount, category_id, ...text } = values;
  const linked = transfer && (other || isHiddenLink(transaction));
  const own = { merchant: linked ? null : text.merchant || null, note: text.note || null };
  if (category_id) own.category_id = category_id;
  else if (transaction) throw new Error('Choose a category.');
  if (!transaction?.transfer_received)
    Object.assign(own, linkDetails({ ...values, transfer, currency }, transaction, other));
  if (!transaction && !own.transfer_account_id) delete own.transfer_account_id;
  if (transaction?.transfer_received) return { note: own.note, category_id: own.category_id };
  if (transaction?.imported) return { ...own, description: text.description || null };
  const size = toMinor(amount, exponentOf(currency));
  if (!size || size < 0) throw new Error('Enter an amount above zero.');
  const source = {
    date,
    amount_minor: direction === 'in' ? size : -size,
    description: text.description || null,
  };
  return transaction ? { ...source, ...own } : { account_id, ...source, ...own };
}

/** The line under the dialog's title: why some of it is locked, or the currency. */
export function subtitle(transaction, currency) {
  if (transaction?.transfer_received) return 'Sent to you: only its sender can change the rest';
  if (transaction?.imported) return 'Its date and amount came from a statement';
  return currency;
}
