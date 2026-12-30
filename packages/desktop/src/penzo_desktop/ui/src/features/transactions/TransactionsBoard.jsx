import { useState } from 'react';
import {
  deleteTransaction,
  changeTransactions,
  getTransaction,
} from '../../api/transactions/index.js';
import { useAction } from '../../hooks/useAction.js';
import { useTransactionColumns } from '../../hooks/useTransactionColumns.js';
import ColumnPicker from '../../shared/components/ColumnPicker/ColumnPicker.jsx';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import Pager from '../../shared/components/Pager/Pager.jsx';
import { ConvertedContext } from '../../shared/components/ShowIn/ConvertedContext.js';
import { useShowIn } from '../../shared/components/ShowIn/useShowIn.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import { useAddonActions } from '../../hooks/useAddonActions.js';
import BulkBar from './BulkBar.jsx';
import { COLUMNS } from './columns.js';
import DeleteDialog from './DeleteDialog.jsx';
import EmptyTransactions from './EmptyTransactions.jsx';
import ExportMenu from './ExportMenu.jsx';
import { exportRequest } from './exportRequest.js';
import { NO_FILTERS } from './query.js';
import { showInRequest } from './showInRequest.js';
import EditingDialog from './EditingDialog.jsx';
import TransactionFilters from './TransactionFilters.jsx';
import SuggestionBanner from './links/SuggestionBanner.jsx';
import TransactionTotals from './TransactionTotals.jsx';
import TransactionsTable from './TransactionsTable.jsx';
import { targetFilters, useOpenTarget } from './useOpenTarget.js';
import { useSelection } from '../../hooks/useSelection.js';
import { useStatementViewer } from './useStatementViewer.jsx';
import { useTransactions } from './useTransactions.js';

/**
 * The filters, totals, table and dialogs of a list of transactions, under `heading`.
 * With an `accountId` only that account's transactions are listed.
 */
export default function TransactionsBoard(props) {
  const { session, pageSize = 10, everyone, accountId, heading, scopeToggle, onChanged } = props;
  const { target } = props;
  const list = useTransactions(pageSize, everyone, accountId, target && targetFilters(target));
  const { data, lookups } = list;
  // null: nothing open. 'new': adding. Otherwise the transaction being edited.
  const [editing, setEditing] = useState(null);
  useOpenTarget(data, target, setEditing);
  const [deleting, setDeleting] = useState(null);
  const action = useAction();
  const unlocked = useAddonActions();
  const statement = useStatementViewer(unlocked);
  const [columns, chooseColumns] = useTransactionColumns(session.profile_id);
  const selection = useSelection(
    JSON.stringify([list.filters, list.sort, list.paging.page, list.paging.size, everyone]),
  );
  // Statements and hand entries go to accounts of one's own that can be changed.
  const own = (lookups?.accounts ?? []).filter(
    (each) => each.profile_id === session.profile_id && !each.read_only,
  );
  // On an account's page a new transaction starts on it, and only if it can take one.
  const writable =
    !accountId || own.some((each) => each.id === accountId)
      ? [...own].sort((a, b) => (b.id === accountId) - (a.id === accountId))
      : [];
  const [showIn, converted] = useShowIn(
    showInRequest(data?.items, list.filters, everyone, accountId),
  );
  const change = (work) =>
    action.run(async () => {
      await work();
      list.reload();
      onChanged?.();
    });

  const filtered = Object.values(list.filters).some((value) => String(value).trim() !== '');
  // With nothing recorded yet, the add button sits in the empty card instead of the header.
  const blank = data?.total_count === 0 && !filtered;
  const add = writable.length > 0 && (
    <button type="button" className="button-primary" onClick={() => setEditing('new')}>
      <Icon name="plus-lg" /> Add a transaction
    </button>
  );

  const actions = (
    <>
      {!accountId && <SuggestionBanner onChanged={() => change(() => {})} />}
      {!blank && add}
    </>
  );
  const header = heading(data, accountId ? !blank && add : actions, writable);
  const error = list.error || action.error;
  if (!data || !lookups) {
    return (
      <>
        {header}
        {error ? <ErrorBanner message={error} /> : <Skeleton />}
      </>
    );
  }

  const { page, size } = list.paging;
  const view = {
    current: page,
    pages: Math.max(1, Math.ceil(data.total_count / size)),
    start: page * size,
    shown: data.items,
  };
  return (
    <>
      {header}
      <ErrorBanner message={error} onClose={list.error ? undefined : action.clear} />
      <div className="accounts-toolbar">
        <TransactionFilters
          fixedAccount={Boolean(accountId)}
          filters={list.filters}
          lookups={lookups}
          onChange={list.setFilters}
        >
          {scopeToggle?.(list.paging)}
        </TransactionFilters>
        <div className="toolbar-show-in">{showIn}</div>
        <ColumnPicker columns={COLUMNS} shown={columns} onChange={chooseColumns} />
        <ExportMenu
          request={() => exportRequest(list, columns, everyone, accountId)}
          unlocked={unlocked}
          run={action.run}
        />
      </div>
      <TransactionTotals totals={data.totals} choosable={!accountId} />
      <BulkBar
        // Starts afresh once nothing is ticked.
        key={selection.ids.size > 0 ? 'ticked' : 'none'}
        count={selection.ids.size}
        allowed={unlocked('transactions.set-category')}
        categories={lookups.categories}
        merchants={lookups.savedMerchants}
        merchantTypes={lookups.merchantTypes}
        onChange={(changes) =>
          change(async () => {
            await changeTransactions([...selection.ids], changes);
            selection.set([]);
          })
        }
      />
      {data.items.length ? (
        <ConvertedContext value={converted}>
          <TransactionsTable
            items={data.items}
            columns={columns}
            lookups={lookups}
            sort={list.sort}
            onSort={list.sortBy}
            selection={selection}
            onEdit={setEditing}
            onDelete={setDeleting}
            onView={statement.onView}
          />
        </ConvertedContext>
      ) : (
        <EmptyTransactions
          filtered={filtered}
          fixedAccount={Boolean(accountId)}
          canAdd={writable.length > 0}
          onClear={() => list.setFilters(NO_FILTERS)}
        >
          {add}
        </EmptyTransactions>
      )}
      <Pager total={data.total_count} view={view} paging={list.paging} />
      {statement.viewer}
      {editing && (
        <EditingDialog
          editing={editing}
          accounts={writable}
          lookups={lookups}
          change={change}
          onSaved={() => {
            list.reload();
            onChanged?.();
          }}
          onClose={() => setEditing(null)}
          onOpen={(id) => action.run(async () => setEditing(await getTransaction(id)))}
        />
      )}
      {deleting && (
        <DeleteDialog
          row={deleting}
          categories={lookups.categories}
          onCancel={() => setDeleting(null)}
          onConfirm={() => {
            setDeleting(null);
            change(() => deleteTransaction(deleting.id));
          }}
        />
      )}
    </>
  );
}
