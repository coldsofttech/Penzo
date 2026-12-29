// A transfer between currencies: its fee, rate and two amounts. Whole numbers only, so no
// floats; the server works the same figures out again from what is sent.
import { exponentOf, toMinor, toText } from '../../shared/money.js';

const DIGITS = 8;
const ten = (places) => 10n ** BigInt(places);
const halfUp = (top, bottom) => (2n * top + bottom) / (2n * bottom);

/** "105.25" as `[10525n, 2]`, or null when it is not a rate above zero. */
function rateParts(text) {
  const match = /^(\d{1,9})(?:\.(\d{0,12}))?$/.exec(text.trim());
  if (!match) return null;
  const fraction = match[2] ?? '';
  const digits = BigInt(match[1] + fraction);
  return digits ? [digits, fraction.length] : null;
}

/** What one unit sent bought, to eight significant digits. */
function rateText(sent, received, sentPlaces, receivedPlaces) {
  const top = BigInt(received) * ten(sentPlaces);
  const bottom = BigInt(sent) * ten(receivedPlaces);
  let places = DIGITS - (String(top).length - String(bottom).length);
  const quotient = () =>
    places < 0 ? halfUp(top, bottom * ten(-places)) : halfUp(top * ten(places), bottom);
  let found = quotient();
  if (found >= ten(DIGITS)) {
    places -= 1;
    found = quotient();
  }
  if (places <= 0) return String(found * ten(-places));
  const digits = String(found).padStart(places + 1, '0');
  const fraction = digits.slice(-places).replace(/0+$/, '');
  return `${digits.slice(0, -places)}${fraction && '.'}${fraction}`;
}

/** The other side's minor units at a rate, or null. `shift` is its decimal places less ours. */
function atRate(mine, rate, fee, sends, shift) {
  const parts = rateParts(rate);
  if (!parts || mine === null || (sends && mine <= fee)) return null;
  const [digits, places] = parts;
  const up = ten(Math.max(shift, 0));
  const down = ten(Math.max(-shift, 0));
  const found = sends
    ? halfUp(BigInt(mine - fee) * digits * up, ten(places) * down)
    : halfUp(BigInt(mine) * ten(places) * up, digits * down) + BigInt(fee);
  return Number(found);
}

/**
 * What the form shows for a transfer to or from `other`: the sending currency, and the other
 * side's amount and the rate, whichever was typed and the one worked out from it.
 */
export function fxView(values, currency, other) {
  const sends = values.direction !== 'in';
  const [from, to] = sends ? [currency, other.currency] : [other.currency, currency];
  const places = exponentOf(currency);
  const otherPlaces = exponentOf(other.currency);
  const mine = toMinor(values.amount, places);
  const fee = toMinor(values.fee || '0', exponentOf(from)) ?? 0;
  const theirs = values.rate
    ? atRate(mine, values.rate, fee, sends, otherPlaces - places)
    : toMinor(values.received, otherPlaces);
  const [sent, got] = sends ? [mine, theirs] : [theirs, mine];
  const known = sent > fee && got > 0;
  return {
    from,
    to,
    // What was converted, once both sides are known: the amount sent less the fee.
    converted: known
      ? `${toText(sent - fee, exponentOf(from))} ${from} = ${toText(got, exponentOf(to))} ${to}`
      : undefined,
    received: values.rate ? toText(theirs, otherPlaces) : values.received,
    rate: values.rate || (known ? rateText(sent - fee, got, exponentOf(from), exponentOf(to)) : ''),
  };
}

/** The fee, and the rate or the other side's amount, to send. Throws what needs fixing. */
export function fxDetails(values, currency, other) {
  const from = values.direction === 'in' ? other.currency : currency;
  const fee = toMinor(values.fee || '0', exponentOf(from));
  if (fee === null || fee < 0) throw new Error(`Enter the fee in ${from}.`);
  if (values.rate) {
    if (!rateParts(values.rate)) throw new Error('Enter a rate above zero.');
    return { transfer_fee_minor: fee, transfer_rate: values.rate.trim() };
  }
  const minor = toMinor(values.received, exponentOf(other.currency));
  if (!minor || minor < 0) throw new Error(`Enter the amount in ${other.currency}.`);
  return { transfer_fee_minor: fee, transfer_amount_minor: minor };
}
