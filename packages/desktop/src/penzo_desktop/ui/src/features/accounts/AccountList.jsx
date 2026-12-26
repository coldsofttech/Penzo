import Pager from '../../shared/components/Pager/Pager.jsx';
import { paginate } from '../../shared/paginate.js';
import AccountFilters from './AccountFilters.jsx';
import AccountRow from './AccountRow.jsx';
import AccountsTable from './AccountsTable.jsx';
import NoMatches from './NoMatches.jsx';
import { filterAccounts, filterChoices, NO_FILTERS, usableFilters } from './filters.js';

/** The accounts as rows or cards, with search, filters, sorting and pages. */
export default function AccountList({ accounts, view, actionsFor, profile, state }) {
  const { sort, sortBy, filters, setFilters, paging } = state;
  const choices = filterChoices(accounts);
  const applied = usableFilters(filters, choices);
  const matches = filterAccounts(accounts, applied);
  const bar = <AccountFilters filters={applied} choices={choices} onChange={setFilters} />;
  const cards = paginate(matches, paging);

  return (
    <>
      {view === 'rows' ? (
        <AccountsTable
          accounts={matches}
          sort={sort}
          onSort={sortBy}
          actionsFor={actionsFor}
          profile={profile}
          paging={paging}
        >
          {bar}
        </AccountsTable>
      ) : (
        <>
          <div className="accounts-toolbar">{bar}</div>
          <ul className="accounts accounts--cards">
            {cards.shown.map((account) => (
              <AccountRow key={account.id} account={account} {...actionsFor(account)} />
            ))}
          </ul>
          <Pager total={matches.length} view={cards} paging={paging} />
        </>
      )}
      {!matches.length && (
        <NoMatches total={accounts.length} onClear={() => setFilters(NO_FILTERS)} />
      )}
    </>
  );
}
