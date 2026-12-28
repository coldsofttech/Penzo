import { useId, useState } from 'react';
import { TYPE_ICONS } from '../../shared/accountIcons.js';
import DateField from '../../shared/components/DateField/DateField.jsx';
import { todayIso } from '../../shared/components/DateField/dates.js';
import EditDialog from '../../shared/components/EditDialog/EditDialog.jsx';
import Field from '../../shared/components/Field/Field.jsx';
import ListSelect from '../../shared/components/ListSelect/ListSelect.jsx';
import DescriptionField from './DescriptionField.jsx';
import { categoryChoices, isRefund, refundCategoryId } from './categoryChoices.js';
import { merchantChoices } from './merchantChoices.js';
import { originalDescription, startValues, subtitle, toDetails } from './transactionForm.js';
import TransactionKind from './TransactionKind.jsx';
import TransactionPreview from './TransactionPreview.jsx';
import {
  defaultTransferId,
  isHiddenLink,
  isTransfer,
  transferIds,
  categoryFor,
} from './transfer.js';
import TransferFields from './TransferFields.jsx';

/** Add a transaction by hand, or edit `transaction`. */
export default function TransactionDialog(props) {
  const { transaction, accounts, categories, onSave, onCancel } = props;
  const { merchants = [], merchantTypes = [], targets = [] } = props;
  const [values, setValues] = useState(() =>
    startValues(transaction, [...accounts, ...targets], todayIso()),
  );
  const [refund, setRefund] = useState(() => isRefund(transaction, categories));
  const [transfer, setTransfer] = useState(() => isTransfer(transaction, categories));
  const noteId = useId();
  // Another profile sent it: only the note and category are yours to change.
  const received = Boolean(transaction?.transfer_received);
  const locked = Boolean(transaction?.imported) || received;
  const set = (name) => (value) => setValues((last) => ({ ...last, [name]: value }));
  const account = accounts.find((each) => each.id === values.account_id);
  const currency = transaction?.currency ?? account?.currency;
  const choices = categoryChoices(
    categories,
    transaction,
    values.direction,
    refund,
    // A receiver may file what arrived however they like.
    transfer && !received,
  );
  const others = [...accounts.filter((each) => each.id !== values.account_id), ...targets];
  const other = transfer ? others.find((each) => each.id === values.transfer_account_id) : null;
  // A category that no longer suits goes back to where it started.
  const turn = (direction, isBack, asTransfer = transfer) => {
    const allowed = categoryChoices(categories, transaction, direction, isBack, asTransfer);
    const kept = allowed.some((each) => each.value === values.category_id);
    let category_id = kept ? values.category_id : (transaction?.category_id ?? '');
    // Switching Refund on or off picks its category, or lets go of it.
    if (isBack !== refund) {
      category_id = isBack ? refundCategoryId(categories) : (transaction?.category_id ?? '');
    }
    setRefund(isBack);
    setValues((last) => ({ ...last, direction, category_id }));
  };
  const switchTransfer = (on) => {
    const own = transaction?.category_id;
    const ids = transferIds(categories);
    const usual = on ? defaultTransferId(categories) : '';
    const category_id = own && ids.has(own) === on ? own : usual;
    const first = transaction?.transfer_account_id ?? '';
    const target = others.find((each) => each.id === first);
    setTransfer(on);
    setRefund(false);
    setValues((last) => ({
      ...last,
      category_id: on ? categoryFor(categories, target, last.merchant, category_id) : category_id,
      transfer_account_id: on ? first : '',
    }));
  };
  const sendTo = (choice) => {
    const target = others.find((each) => each.id === choice.transfer_account_id);
    setValues((last) => ({
      ...last,
      ...choice,
      category_id: categoryFor(categories, target, choice.merchant, last.category_id),
    }));
  };
  const chosenCategory = choices.find((each) => each.value === values.category_id);
  return (
    <EditDialog
      className="tx-dialog"
      icon={transaction ? 'pencil' : 'plus-lg'}
      title={transaction ? 'Edit transaction' : 'Add a transaction'}
      subtitle={subtitle(transaction, currency)}
      onCancel={onCancel}
      onSave={async () => {
        // A new transfer says where it went; one already filed that way can stay as it is.
        const asks = transfer && !received && !isTransfer(transaction, categories);
        if (asks && !other && !values.merchant) throw new Error('Choose where the money went.');
        await onSave(toDetails(values, currency, transaction, transfer, other));
      }}
    >
      <TransactionPreview
        values={values}
        currency={currency}
        transfer={transfer}
        account={transaction?.account_name ?? account?.name}
        other={other && (other.owner_name ? `${other.name} (${other.owner_name})` : other.name)}
        category={values.category_id ? chosenCategory?.label : 'Auto-detect category'}
      />
      <div className="tx-grid">
        <TransactionKind
          locked={locked}
          direction={values.direction}
          refund={refund}
          transfer={transfer}
          canTransfer={!received && transferIds(categories).size > 0}
          onDirection={(direction) => turn(direction, direction === 'in' && refund)}
          onRefund={(isBack) => {
            setTransfer(false);
            turn('in', isBack, false);
          }}
          onTransfer={switchTransfer}
        />
        {!transaction && (
          <div className="tx-required">
            <ListSelect
              label="Account"
              searchable
              value={values.account_id}
              onChoose={set('account_id')}
              options={accounts.map((each) => ({
                value: each.id,
                label: `${each.name} (${each.currency})`,
                icon: TYPE_ICONS.get(each.type) ?? 'folder',
              }))}
            />
          </div>
        )}
        {!locked && (
          <>
            <Field
              label="Amount"
              inputMode="decimal"
              placeholder="0.00"
              required
              value={values.amount}
              onChange={set('amount')}
            />
            <DateField label="Date" required value={values.date} onChange={set('date')} />
          </>
        )}
        <ListSelect
          label="Category"
          searchable
          value={values.category_id}
          onChoose={set('category_id')}
          options={choices}
        />
        {transfer && !received && !isHiddenLink(transaction) && (
          <TransferFields
            moneyIn={values.direction === 'in'}
            accounts={others}
            merchants={merchants}
            merchantTypes={merchantTypes}
            merchant={values.merchant}
            other={other}
            currency={currency}
            received={values.received}
            onChoose={sendTo}
            onReceived={set('received')}
          />
        )}
        {!received && !transfer && (
          <ListSelect
            label="Merchant"
            searchable
            addable
            value={values.merchant}
            onChoose={(name) => set('merchant')(name.slice(0, 60))}
            options={merchantChoices(merchants, merchantTypes, transaction, values.merchant)}
          />
        )}
        {!received && (
          <DescriptionField
            value={values.description}
            original={originalDescription(transaction)}
            onChange={set('description')}
          />
        )}
        <p className="field tx-wide">
          <label htmlFor={noteId}>Note</label>
          <textarea
            id={noteId}
            rows={2}
            maxLength={500}
            value={values.note}
            onChange={(event) => set('note')(event.target.value)}
          />
        </p>
      </div>
    </EditDialog>
  );
}
