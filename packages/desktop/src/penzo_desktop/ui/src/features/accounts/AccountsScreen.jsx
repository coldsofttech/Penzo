import { useState } from 'react';
import {
  closeAccount,
  createAccount,
  deleteAccount,
  getAccountContents,
  reopenAccount,
  updateAccount,
} from '../../api/accounts/index.js';
import Icon from '../../shared/components/Icon/Icon.jsx';
import ProBadge from '../../shared/components/ProBadge/ProBadge.jsx';
import UpgradePrompt from '../../shared/components/UpgradePrompt/UpgradePrompt.jsx';
import { ACCOUNT_LIMIT } from '../../shared/components/UpgradePrompt/messages.js';
import AccountDialogs from './AccountDialogs.jsx';
import AccountFilters from './AccountFilters.jsx';
import AccountForm from './AccountForm.jsx';
import AccountsHeader from './AccountsHeader.jsx';
import AccountRow from './AccountRow.jsx';
import AccountsTable from './AccountsTable.jsx';
import EmptyAccounts from './EmptyAccounts.jsx';
import NoMatches from './NoMatches.jsx';
import { filterAccounts, filterChoices, NO_FILTERS, usableFilters } from './filters.js';
import { useAccounts } from './useAccounts.js';
import { useSort } from './useSort.js';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';

/** The signed-in profile's own accounts. */
export default function AccountsScreen({ session, view = 'rows' }) {
  const { data, change, load, error } = useAccounts();
  // null: the list. 'new': adding. Otherwise the account being edited.
  const [editing, setEditing] = useState(null);
  // The id of the account being looked at; editing it returns there.
  const [viewing, setViewing] = useState(null);
  const [deleting, setDeleting] = useState(null);
  const [closing, setClosing] = useState(null);
  // The type a quick-start button asked for.
  const [startType, setStartType] = useState(undefined);
  // Held here so it outlasts a visit to the form.
  const [sort, sortBy] = useSort('name');
  const [filters, setFilters] = useState(NO_FILTERS);

  const page = (content, action) => (
    <>
      <AccountsHeader count={data?.accounts.length}>{action}</AccountsHeader>
      {content}
    </>
  );

  if (!data) return page(error ? <p role="alert">{error}</p> : <Skeleton layout={view} />);

  const full = !Object.values(data.room).some(Boolean);

  if (editing === 'new' && full) {
    return page(
      <UpgradePrompt title={ACCOUNT_LIMIT.title} onClose={() => setEditing(null)}>
        {ACCOUNT_LIMIT.text}
      </UpgradePrompt>,
    );
  }

  const askDelete = (account) =>
    change(async () => {
      setDeleting({ account, contents: await getAccountContents(account.id) });
    });

  const viewed = data.accounts.find((each) => each.id === viewing);
  // Leaves a form or view of the account, then does what was confirmed.
  const confirmed = (task) => {
    setDeleting(null);
    setClosing(null);
    setEditing(null);
    setViewing(null);
    change(task);
  };
  const dialogs = (
    <AccountDialogs
      closing={closing}
      deleting={deleting}
      onClosing={setClosing}
      onDeleting={setDeleting}
      onClose={(account) => confirmed(() => closeAccount(account.id))}
      // Reopening stays where it was asked for, so the account can be edited next.
      onReopen={(account) => {
        setClosing(null);
        change(() => reopenAccount(account.id));
      }}
      onDelete={(account) => confirmed(() => deleteAccount(account.id))}
    />
  );

  if (editing || viewed) {
    const account = editing === 'new' ? undefined : (editing ?? viewed);
    const save = async (details) => {
      if (account) await updateAccount(account.id, details);
      else await createAccount(details);
      await load();
      setEditing(null);
    };
    return page(
      <div className="account-panel">
        {error && <p role="alert">{error}</p>}
        <AccountForm
          // A new form for each mode, so the Edit button never turns into Save mid-click.
          key={editing ? 'edit' : 'view'}
          viewing={!editing}
          onEdit={() => setEditing(viewed)}
          onReopen={() => setClosing(viewed)}
          account={account}
          startType={startType}
          room={data.room}
          currencies={data.currencies}
          institutions={data.institutions}
          countries={data.countries}
          rules={data.rules}
          taxRegion={session.tax_region}
          onSave={save}
          onDelete={() => askDelete(account)}
          onClose={() => setClosing(account)}
          onCancel={() => setEditing(null)}
        />
        {dialogs}
      </div>,
    );
  }

  const startNew = (type) => {
    setStartType(type);
    setEditing('new');
  };

  const add = (
    <button type="button" className="button-primary" onClick={() => startNew()}>
      <Icon name="plus-lg" /> Add an account
      {full && <ProBadge />}
    </button>
  );
  const actionsFor = (account) => ({
    onView: () => setViewing(account.id),
    onEdit: () => setEditing(account),
    onClose: () => setClosing(account),
    onReopen: () => setClosing(account),
    onDelete: () => askDelete(account),
  });
  const choices = filterChoices(data.accounts);
  const applied = usableFilters(filters, choices);
  const matches = filterAccounts(data.accounts, applied);
  const bar = <AccountFilters filters={applied} choices={choices} onChange={setFilters} />;
  const list =
    view === 'rows' ? (
      <AccountsTable
        accounts={matches}
        sort={sort}
        onSort={sortBy}
        actionsFor={actionsFor}
        profile={session.profile_id}
      >
        {bar}
      </AccountsTable>
    ) : (
      <>
        <div className="accounts-toolbar">{bar}</div>
        <ul className="accounts accounts--cards">
          {matches.map((account) => (
            <AccountRow key={account.id} account={account} {...actionsFor(account)} />
          ))}
        </ul>
      </>
    );
  const empty = (
    <EmptyAccounts room={data.room} onStart={startNew}>
      {add}
    </EmptyAccounts>
  );
  const listed = data.accounts.length > 0;

  return page(
    <>
      {error && <p role="alert">{error}</p>}
      {listed ? list : empty}
      {listed && !matches.length && (
        <NoMatches total={data.accounts.length} onClear={() => setFilters(NO_FILTERS)} />
      )}
      {dialogs}
    </>,
    listed && add,
  );
}
