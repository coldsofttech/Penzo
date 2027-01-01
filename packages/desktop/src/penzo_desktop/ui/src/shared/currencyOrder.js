/** The currencies in `rows`, the main one first and the rest by code. */
export function currenciesOf(rows, main) {
  const codes = [...new Set(rows.map((row) => row.currency))];
  return codes.sort((a, b) => (b === main) - (a === main) || a.localeCompare(b));
}
