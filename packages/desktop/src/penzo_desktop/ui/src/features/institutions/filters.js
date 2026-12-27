import { countryOptions, offeredCountries, offeredIn } from '../../shared/countries.js';
import { sourceOf } from './types.js';

export const NO_FILTERS = { search: '', kind: '', country: '', source: '' };

// Not a country code, so it cannot clash with one.
const EVERYWHERE = 'everywhere';

const isEverywhere = (institution) => !offeredCountries(institution).length;

/** What the country filter offers: the countries in use, and Everywhere if any has none. */
export const countryChoices = (institutions) => [
  ...countryOptions([...new Set(institutions.flatMap(offeredCountries))].sort()),
  ...(institutions.some(isEverywhere) ? [{ value: EVERYWHERE, label: 'Everywhere' }] : []),
];

// A country also finds what is offered everywhere, as that includes it.
const inCountry = (institution, choice) =>
  choice === EVERYWHERE ? isEverywhere(institution) : offeredIn(institution, choice);

/** The filters, dropping a country that no institution has any more. */
export const usableFilters = (filters, countries) => ({
  ...filters,
  country: countries.some((option) => option.value === filters.country) ? filters.country : '',
});

/** The institutions that pass every filter. */
export function filterInstitutions(institutions, { search, kind, country, source }) {
  const wanted = search.trim().toLocaleLowerCase();
  return institutions.filter(
    (each) =>
      (!kind || each.kind === kind) &&
      (!country || inCountry(each, country)) &&
      (!source || sourceOf(each) === source) &&
      (!wanted || each.name.toLocaleLowerCase().includes(wanted)),
  );
}
