import { useState } from 'react';
import {
  addTransaction,
  deleteTransaction,
  setTransactionCategories,
  updateTransaction,
} from '../../api/transactions/index.js';
import { useAction } from '../../hooks/useAction.js';
import { useTransactionColumns } from '../../hooks/useTransactionColumns.js';
import ColumnPicker from '../../shared/components/ColumnPicker/ColumnPicker.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import Pager from '../../shared/components/Pager/Pager.jsx';
import Skeleton from '../../shared/components/Skeleton/Skeleton.jsx';
import BulkBar from './BulkBar.jsx';
import { COLUMNS } from './columns.js';
import DeleteDialog from './DeleteDialog.jsx';
import EmptyTransactions from './EmptyTransactions.jsx';
import { NO_FILTERS } from './query.js';
import { saveMerchant } from './saveMerchant.js';
import TransactionDialog from './TransactionDialog.jsx';
import TransactionFilters from './TransactionFilters.jsx';
import TransactionTotals from './TransactionTotals.jsx';
import TransactionsTable from './TransactionsTable.jsx';
import { targetFilters, useOpenTarget } from './useOpenTarget.js';
import { useSelection } from './useSelection.js';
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

  const header = heading(data, add && !blank ? add : null);
  const error = list.error || action.error;
  if (!data || !lookups) {
    return (
      <>
        {header}
        {error ? <p role="alert">{error}</p> : <Skeleton />}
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
      {error && <p role="alert">{error}</p>}
      <div className="accounts-toolbar">
        <TransactionFilters
          fixedAccount={Boolean(accountId)}
          filters={list.filters}
          lookups={lookups}
          onChange={list.setFilters}
        >
          {scopeToggle?.(list.paging)}
        </TransactionFilters>
        <ColumnPicker columns={COLUMNS} shown={columns} onChange={chooseColumns} />
      </div>
      <TransactionTotals totals={data.totals} />
      <BulkBar
        count={selection.ids.size}
        allowed={data.can_change_in_bulk}
        categories={lookups.categories}
        onChange={(category) =>
          change(async () => {
            await setTransactionCategories([...selection.ids], category);
            selection.set([]);
          })
        }
      />
      {data.items.length ? (
        <TransactionsTable
          items={data.items}
          columns={columns}
          lookups={lookups}
          sort={list.sort}
          onSort={list.sortBy}
          selection={selection}
          onEdit={setEditing}
          onDelete={setDeleting}
        />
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
      {editing && (
        <TransactionDialog
          transaction={editing === 'new' ? undefined : editing}
          accounts={writable}
          categories={lookups.categories}
          merchants={lookups.savedMerchants}
          merchantTypes={lookups.merchantTypes}
          targets={lookups.targets}
          onCancel={() => setEditing(null)}
          onSave={async (details) => {
            const before = editing === 'new' ? undefined : editing;
            const saved = before
              ? await updateTransaction(before.id, details)
              : await addTransaction(details);
            setEditing(null);
            list.reload();
            onChanged?.();
            // The transaction is saved by now, so a refusal here is only reported.
            // Only a merchant that was chosen is kept, not one Penzo filled in.
            if (details.merchant) {
              change(() => saveMerchant(lookups.savedMerchants, before, saved));
            }
          }}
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
