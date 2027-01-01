import { countryLabel, offeredCountries } from '../../shared/countries.js';
import { kindLabel, sourceLabel } from './types.js';

/** An institution as the table shows it, so it sorts by what is read. */
export const tableRow = (institution) => ({
  institution,
  values: {
    name: institution.name,
    kind: kindLabel(institution.kind) ?? '',
    country: offeredCountries(institution).map(countryLabel).join(', ') || 'Everywhere',
    source: sourceLabel(institution),
  },
});
