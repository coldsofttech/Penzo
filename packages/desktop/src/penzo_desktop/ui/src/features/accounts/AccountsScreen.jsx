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
import { rowActions } from './accountActions.js';
import AccountList from './AccountList.jsx';
import AccountsHeader from './AccountsHeader.jsx';
import AccountPanel from './AccountPanel.jsx';
import EmptyAccounts from './EmptyAccounts.jsx';
import { NO_FILTERS, ownedBy } from './filters.js';
import { inScope } from './owners.js';
import ScopeToggle from '../../shared/components/ScopeToggle/ScopeToggle.jsx';
import { useAccounts } from './useAccounts.js';
import { useListState } from '../../hooks/useListState.js';
import { useAccountsScope } from '../../hooks/useAccountsScope.js';
import ImportButton from './import/ImportButton.jsx';
import ImportPanel from './import/ImportPanel.jsx';
import { useImporting } from './import/useImporting.js';
import ViewingActions from './ViewingActions.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';

/** The signed-in profile's accounts; the admin can also look at everyone else's. */
export default function AccountsScreen({ session, view = 'rows', pageSize = 10, ...on }) {
  const admin = session.is_admin ? session.profile_id : null;
  const { data, change, load, error } = useAccounts(admin);
  // null: the list. 'new': adding. Otherwise the account being edited.
  const [editing, setEditing] = useState(null);
  // The id of the account being looked at; editing it returns there.
  const [viewing, setViewing] = useState(on.openId ?? null);
  const [deleting, setDeleting] = useState(null);
  const [closing, setClosing] = useState(null);
  const { importing, start, done } = useImporting(setViewing);
  // The type a quick-start button asked for.
  const [startType, setStartType] = useState(undefined);
  // Held here so it outlasts a visit to the form.
  const list = useListState(NO_FILTERS, pageSize);
  const [scope, chooseScope] = useAccountsScope(session.profile_id);
  const own = Boolean(admin) && scope === 'own';
  const scoped = data && inScope(data.accounts, own);
  const inView = own ? scoped : scoped?.filter((each) => ownedBy(each, list.filters.profile_id));

  const page = (content, action, name) => (
    <>
      <AccountsHeader
        name={name}
        count={inView?.length}
        others={inView?.some((each) => each.own === false)}
      >
        {action}
      </AccountsHeader>
      {content}
    </>
  );

  if (!data) return page(error ? <p role="alert">{error}</p> : <Skeleton layout={view} />);

  if (importing) {
    const { accounts, institutions } = data;
    return <ImportPanel {...{ accounts, institutions, ...on }} initial={importing} onDone={done} />;
  }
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
      // A newly typed name is something for the admin to hear about.
      on.onSaved?.();
    };
    return page(
      <AccountPanel
        editing={Boolean(editing)}
        account={account}
        data={data}
        session={session}
        startType={startType}
        pageSize={pageSize}
        error={error}
        onSave={save}
        onEdit={() => setEditing(viewed)}
        onDelete={() => askDelete(account)}
        onClose={() => setClosing(account)}
        onReopen={() => setClosing(viewed)}
        onCancel={() => setEditing(null)}
        onChanged={load}
      >
        {dialogs}
      </AccountPanel>,
      !editing && <ViewingActions {...{ account: viewed, start, setViewing }} />,
      account?.name,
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
  const actionsFor = rowActions(setViewing, setEditing, setClosing, askDelete);
  const empty = (
    <EmptyAccounts room={data.room} onStart={startNew}>
      {add}
    </EmptyAccounts>
  );
  const listed = data.accounts.length > 0;
  const toggle = admin && (
    <ScopeToggle
      scope={scope}
      onScope={(next) => {
        chooseScope(next);
        list.paging.setPage(0);
      }}
    />
  );

  return page(
    <>
      {error && <p role="alert">{error}</p>}
      {listed ? (
        <AccountList
          accounts={scoped}
          me={own ? undefined : data.me}
          toggle={toggle}
          empty={empty}
          view={view}
          actionsFor={actionsFor}
          profile={session.profile_id}
          state={list}
        />
      ) : (
        empty
      )}
      {dialogs}
    </>,
    // The empty list has its own button.
    scoped.length > 0 && (
      <ImportButton accounts={data.accounts} onClick={start}>
        {add}
      </ImportButton>
    ),
  );
}
