// Checks typed numbers against the rules the library serves, which it applies again on save.
const BANK_TYPES = new Set(['current', 'savings']);

// Patterns come from the library's own rules file, never from what was typed.
// eslint-disable-next-line security/detect-non-literal-regexp
const fits = (pattern, text) => new RegExp(`^(?:${pattern})$`).test(text);

/** The stored form of what was typed. */
const compact = (name, value) =>
  name === 'email' ? value.trim() : value.replace(/[ -]/g, '').toUpperCase();

/** The US routing number checksum. */
const isAba = (number) =>
  [...number].reduce((sum, digit, i) => sum + Number(digit) * [3, 7, 1][i % 3], 0) % 10 === 0;

/** Whether `number` is an IBAN of this country with a correct checksum (mod 97). */
function isIban(number, country, length) {
  if (number.length !== length || !fits(`${country}[0-9]{2}[0-9A-Z]+`, number)) return false;
  let remainder = 0;
  for (const char of number.slice(4) + number.slice(0, 4)) {
    const value = parseInt(char, 36);
    remainder = (remainder * (value > 9 ? 100 : 10) + value) % 97;
  }
  return remainder === 1;
}

/** The country's own account number rule, which only bank accounts follow. */
const countryRule = (rules, name, type, country) =>
  name === 'account_number' && BANK_TYPES.has(type)
    ? Reflect.get(rules.countries, country)
    : undefined;

/** The identifier's rule, or the tighter one its account type has. */
const ruleFor = (rules, name, type) =>
  Reflect.get(Reflect.get(rules.types ?? {}, type) ?? {}, name) ??
  Reflect.get(rules.identifiers, name);

function problem(rules, name, text, type, country) {
  const local = countryRule(rules, name, type, country);
  if (local) {
    const valid =
      (local.pattern && fits(local.pattern, text)) ||
      (local.iban && isIban(text, country, local.iban));
    return valid ? '' : local.message;
  }
  const rule = ruleFor(rules, name, type);
  const valid = fits(rule.pattern, text) && (rule.checksum !== 'aba' || isAba(text));
  return valid ? '' : rule.message;
}

/** The longest stored form a field takes. An IBAN starts with letters, a local number does not. */
function limit(rules, name, text, type, country) {
  const local = countryRule(rules, name, type, country);
  if (!local) return ruleFor(rules, name, type)?.max_length ?? Infinity;
  return /^[A-Z]/.test(text) ? (local.iban ?? local.max_length) : (local.max_length ?? local.iban);
}

/** `after`, keeping the old value of any field that was made longer than its rule allows. */
export function withinLimits(rules, before, after, type, country) {
  if (!rules) return after;
  return Object.fromEntries(
    Object.entries(after).map(([name, value]) => {
      const old = Reflect.get(before, name);
      const text = compact(name, value);
      const tooLong =
        text.length > limit(rules, name, text, type, country) &&
        text.length > compact(name, old).length;
      return [name, tooLong ? old : value];
    }),
  );
}

/** What is wrong with each filled-in field, by name. Empty without rules. */
export function identifierProblems(rules, fields, values, type, country) {
  if (!rules) return {};
  return Object.fromEntries(
    fields
      .map(({ name }) => [name, compact(name, Reflect.get(values, name))])
      .filter(([, text]) => text)
      .map(([name, text]) => [name, problem(rules, name, text, type, country)]),
  );
}
