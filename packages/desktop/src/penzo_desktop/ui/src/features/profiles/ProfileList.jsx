import NoMatches from '../../shared/components/NoMatches/NoMatches.jsx';
import Pager from '../../shared/components/Pager/Pager.jsx';
import { paginate } from '../../shared/paginate.js';
import { sortRows } from '../../shared/sortRows.js';
import { profileRow } from './details.js';
import ProfileCard from './ProfileCard.jsx';
import ProfileFilters from './ProfileFilters.jsx';
import ProfilesTable from './ProfilesTable.jsx';
import { filterProfiles, NO_FILTERS } from './filters.js';

/** The profiles as rows or cards, with search, filters and sorting. */
export default function ProfileList({ profiles, adminId, view, actionsFor, state }) {
  const { sort, sortBy, filters, setFilters, paging } = state;
  const matches = filterProfiles(profiles.map(profileRow), filters);
  const bar = <ProfileFilters filters={filters} onChange={setFilters} />;
  const total = profiles.length;
  const cards = paginate(sortRows(matches, sort), paging);

  return (
    <>
      {view === 'rows' ? (
        <ProfilesTable
          rows={matches}
          sort={sort}
          onSort={sortBy}
          actionsFor={actionsFor}
          adminId={adminId}
          paging={paging}
        >
          {bar}
        </ProfilesTable>
      ) : (
        <>
          <div className="accounts-toolbar">{bar}</div>
          <ul className="accounts accounts--cards">
            {cards.shown.map(({ profile, values }) => (
              <ProfileCard
                key={profile.id}
                profile={profile}
                values={values}
                isAdmin={profile.id === adminId}
                {...actionsFor(profile)}
              />
            ))}
          </ul>
          <Pager total={matches.length} view={cards} paging={paging} />
        </>
      )}
      {!matches.length && (
        <NoMatches
          title="No profiles match these filters."
          hint={`${total === 1 ? '1 is' : `All ${total} are`} hidden. Try another search, or clear the filters.`}
          clearLabel="Show all"
          onClear={() => setFilters(NO_FILTERS)}
        />
      )}
    </>
  );
}
