// The review table's rows. Amounts are edited as text and sent as whole minor units.

// Keeps the request inside the server's 1 MB limit once the file is base64 encoded.
const MAX_FILE_BYTES = 700_000;

/** The file as base64. */
export function encodeFile(file) {
  if (file.size > MAX_FILE_BYTES) {
    return Promise.reject(new Error('Choose a file of 700 KB or less, such as a shorter period.'));
  }
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(String(reader.result).split(',')[1] ?? '');
    reader.onerror = () => reject(new Error('The file could not be opened.'));
    reader.readAsDataURL(file);
  });
}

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

/** Rows to review, those needing attention first. */
export function toReview(rows, exponent) {
  const rank = (row) => (row.problem ? 0 : row.duplicate ? 1 : 2);
  return [...rows]
    .sort((a, b) => rank(a) - rank(b))
    .map((row, key) => ({
      ...row,
      key,
      date: row.date ?? '',
      amount: toText(row.amount_minor, exponent),
    }));
}

export const isComplete = (row, exponent) =>
  Boolean(row.date) && toMinor(row.amount, exponent) !== null;

export const toSave = (rows, exponent) =>
  rows.map(({ amount, date, ...row }) => {
    // Only the table uses the key.
    delete row.key;
    return { ...row, date: date || null, amount_minor: toMinor(amount, exponent) };
  });

/** Statements go into your own accounts, unless the plan made one read-only. */
export const canImport = (account) => account.own !== false && !account.read_only;
