// Money is held as whole minor units; text is only what the person types and reads.

/** Minor units as plain text with `exponent` decimal places; empty for null. */
export function toText(minor, exponent) {
  if (minor === null) return '';
  const digits = String(Math.abs(minor)).padStart(exponent + 1, '0');
  const whole = digits.slice(0, digits.length - exponent);
  const fraction = exponent ? `.${digits.slice(-exponent)}` : '';
  return `${minor < 0 ? '-' : ''}${whole}${fraction}`;
}

/** Minor units, or null when the text is not an amount of this currency. */
export function toMinor(text, exponent) {
  const match = /^(-?)(\d{1,13})(?:\.(\d*))?$/.exec(text.trim().replaceAll(',', ''));
  if (!match || (match[3] ?? '').length > exponent) return null;
  const minor = Number(match[2] + (match[3] ?? '').padEnd(exponent, '0'));
  return match[1] && minor ? -minor : minor;
}

const formats = new Map();

function formatOf(currency) {
  if (!formats.has(currency)) {
    formats.set(
      currency,
      new Intl.NumberFormat('en-GB', {
        style: 'currency',
        currency,
        currencyDisplay: 'narrowSymbol',
      }),
    );
  }
  return formats.get(currency);
}

/** How many decimal places a currency has. */
export const exponentOf = (currency) => formatOf(currency).resolvedOptions().maximumFractionDigits;

/** Minor units with the currency's symbol, such as `-£12.50`. */
export const formatAmount = (minor, currency) =>
  formatOf(currency).format(minor / 10 ** exponentOf(currency));
