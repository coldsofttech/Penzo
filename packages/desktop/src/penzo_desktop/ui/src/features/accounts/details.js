// The optional numbers each account type holds, mirroring the library's rules.
const ACCOUNT_NUMBER = { name: 'account_number', label: 'Account number', maxLength: 42 };

// Bank codes that only one country uses.
const BANK_CODES = new Map([
  ['GB', { name: 'sort_code', label: 'Sort code', maxLength: 8 }],
  ['IN', { name: 'ifsc', label: 'IFSC code', maxLength: 11 }],
  ['US', { name: 'routing_number', label: 'Routing number', maxLength: 11 }],
]);

const TYPE_FIELDS = new Map([
  [
    'credit',
    [
      { name: 'card_ending', label: 'Card ending (last 4 or 5 digits)', maxLength: 5 },
      ACCOUNT_NUMBER,
    ],
  ],
  ['wallet', [{ name: 'email', label: 'Email', maxLength: 254 }]],
  ['other', [ACCOUNT_NUMBER]],
]);

const NAMES = ['account_number', 'sort_code', 'ifsc', 'routing_number', 'card_ending', 'email'];

/** The fields to ask for. Cash has none. */
export function detailFields(type, country) {
  if (type !== 'current' && type !== 'savings') return TYPE_FIELDS.get(type) ?? [];
  const code = BANK_CODES.get(country);
  return code ? [ACCOUNT_NUMBER, code] : [ACCOUNT_NUMBER];
}

/** The numbers an account already has. */
export const storedNumbers = (account) =>
  Object.fromEntries(NAMES.map((name) => [name, (account && Reflect.get(account, name)) || '']));

/**
 * The numbers to save. A new account sends only those filled in. An edit sends all of them,
 * clearing any that its type or country no longer uses.
 */
export function numberChanges(fields, values, editing) {
  const shown = new Set(fields.map((field) => field.name));
  const entries = NAMES.map((name) => [
    name,
    (shown.has(name) && Reflect.get(values, name).trim()) || null,
  ]);
  return Object.fromEntries(editing ? entries : entries.filter(([, value]) => value));
}

// Numbers whose last 4 characters are enough to tell which account or card it is.
const ENDING_SHOWN = new Set(['account_number', 'card_ending']);

function detailText(name, value, revealed) {
  if (!revealed) {
    if (!ENDING_SHOWN.has(name)) return '••••';
    const compact = value.replace(/\s/g, '');
    // A short account number would be given away whole by its ending.
    const short = name === 'account_number' && compact.length <= 4;
    return short ? '••••' : `•••• ${compact.slice(-4)}`;
  }
  if (name === 'sort_code' && /^\d{6}$/.test(value)) return value.match(/\d{2}/g).join('-');
  return value;
}

/**
 * The filled-in details as a card shows them, masked unless `revealed`. With `endingsOnly`, an
 * account or card number is never shown whole: only its ending when revealed, nothing when not.
 */
export const shownDetails = (fields, values, revealed, endingsOnly) =>
  fields
    .map(({ name, label }) => ({ name, label, value: Reflect.get(values, name).trim() }))
    .filter(({ value }) => value)
    .map(({ name, label, value }) => {
      if (!endingsOnly || !ENDING_SHOWN.has(name)) {
        return { name, label, text: detailText(name, value, revealed) };
      }
      return { name, label, text: revealed ? detailText(name, value, false) : '••••' };
    });
