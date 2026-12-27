import NoMatches from '../../shared/components/NoMatches/NoMatches.jsx';
import Pager from '../../shared/components/Pager/Pager.jsx';
import { paginate } from '../../shared/paginate.js';
import InstitutionCard from './InstitutionCard.jsx';
import InstitutionFilters from './InstitutionFilters.jsx';
import InstitutionsTable from './InstitutionsTable.jsx';
import { countryChoices, filterInstitutions, NO_FILTERS, usableFilters } from './filters.js';

/** The institutions as rows or cards, with search, filters and sorting. */
export default function InstitutionList({ institutions, view, actionsFor, profile, state }) {
  const { sort, sortBy, filters, setFilters, paging } = state;
  const countries = countryChoices(institutions);
  const applied = usableFilters(filters, countries);
  const matches = filterInstitutions(institutions, applied);
  const bar = <InstitutionFilters filters={applied} countries={countries} onChange={setFilters} />;
  const total = institutions.length;
  const cards = paginate(matches, paging);

  return (
    <>
      {view === 'rows' ? (
        <InstitutionsTable
          institutions={matches}
          sort={sort}
          onSort={sortBy}
          actionsFor={actionsFor}
          profile={profile}
          paging={paging}
        >
          {bar}
        </InstitutionsTable>
      ) : (
        <>
          <div className="accounts-toolbar">{bar}</div>
          <ul className="accounts accounts--cards">
            {cards.shown.map((institution) => (
              <InstitutionCard
                key={institution.id ?? institution.name}
                institution={institution}
                {...actionsFor(institution)}
              />
            ))}
          </ul>
          <Pager total={matches.length} view={cards} paging={paging} />
        </>
      )}
      {!matches.length && (
        <NoMatches
          title="No banks or companies match these filters."
          hint={`${total === 1 ? '1 is' : `All ${total} are`} hidden. Try another search, or clear the filters.`}
          clearLabel="Show all"
          onClear={() => setFilters(NO_FILTERS)}
        />
      )}
    </>
  );
}
