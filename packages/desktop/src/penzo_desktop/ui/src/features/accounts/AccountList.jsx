import Pager from '../../shared/components/Pager/Pager.jsx';
import { ConvertedContext } from '../../shared/components/ShowIn/ConvertedContext.js';
import { useShowIn } from '../../shared/components/ShowIn/useShowIn.jsx';
import { balanceItems } from '../../shared/currencies.js';
import { paginate } from '../../shared/paginate.js';
import AccountFilters from './AccountFilters.jsx';
import AccountRow from './AccountRow.jsx';
import AccountsTable from './AccountsTable.jsx';
import NoMatches from './NoMatches.jsx';
import { filterAccounts, filterChoices, NO_FILTERS, usableFilters } from './filters.js';

/** The accounts as rows or cards, with search, filters, sorting and pages. */
export default function AccountList({
  accounts,
  me,
  view,
  actionsFor,
  profile,
  state,
  toggle,
  empty,
}) {
  const { sort, sortBy, filters, setFilters, paging } = state;
  const choices = filterChoices(accounts, me);
  // Without `me` there is no User name filter, so no owner is left chosen.
  const applied = usableFilters(me ? filters : { ...filters, profile_id: [] }, choices);
  const matches = filterAccounts(accounts, applied);
  const bar = (
    <AccountFilters filters={applied} choices={choices} onChange={setFilters}>
      {toggle}
    </AccountFilters>
  );
  const cards = paginate(matches, paging);
  const [showIn, converted] = useShowIn({
    page: 'accounts',
    items: balanceItems(matches),
    balances: true,
  });

  // The admin has none of their own, but still needs the way to everyone's.
  if (!accounts.length) {
    return (
      <>
        <div className="accounts-toolbar">{toggle}</div>
        {empty}
      </>
    );
  }

  return (
    <ConvertedContext value={converted}>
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
          <div className="toolbar-show-in">{showIn}</div>
        </AccountsTable>
      ) : (
        <>
          <div className="accounts-toolbar">
            {bar}
            <div className="toolbar-show-in">{showIn}</div>
          </div>
          <ul className="accounts accounts--cards">
            {cards.shown.map((account) => (
              <AccountRow key={account.id} account={account} {...actionsFor(account)} />
            ))}
          </ul>
          <Pager total={matches.length} view={cards} paging={paging} />
        </>
      )}
      {!matches.length && (
        <NoMatches total={accounts.length} family={!!me} onClear={() => setFilters(NO_FILTERS)} />
      )}
    </ConvertedContext>
  );
}
