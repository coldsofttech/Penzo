const names = new Intl.DisplayNames(['en-GB'], { type: 'region' });

export const countryLabel = (code) => (code ? names.of(code) : null);

/** Country codes as dropdown options, by name. */
export const countryOptions = (codes) =>
  codes
    .map((code) => ({ value: code, label: countryLabel(code) }))
    .sort((a, b) => a.label.localeCompare(b.label));

/** The country of each tax region, which calls Great Britain `UK`. */
export const REGION_COUNTRY = new Map([
  ['UK', 'GB'],
  ['IN', 'IN'],
  ['US', 'US'],
]);

/** Where an institution is offered; none means everywhere. */
export const offeredCountries = ({ countries, country }) => countries ?? (country ? [country] : []);

export const offeredIn = (institution, code) => {
  const codes = offeredCountries(institution);
  return !codes.length || codes.includes(code);
};
