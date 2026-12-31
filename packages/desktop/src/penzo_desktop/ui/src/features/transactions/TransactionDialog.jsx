import { useId, useState } from 'react';
import { TYPE_ICONS } from '../../shared/accountIcons.js';
import DateField from '../../shared/components/DateField/DateField.jsx';
import { todayIso } from '../../shared/components/DateField/dates.js';
import EditDialog from '../../shared/components/EditDialog/EditDialog.jsx';
import Field from '../../shared/components/Field/Field.jsx';
import ListSelect from '../../shared/components/ListSelect/ListSelect.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import { currenciesOf } from '../../shared/currencies.js';
import { counterparts, otherSide } from './currencyChoice.js';
import DescriptionField from './DescriptionField.jsx';
import { categoryChoices } from './categoryChoices.js';
import NewRefundLink from './links/NewRefundLink.jsx';
import RefundLink from './links/RefundLink.jsx';
import { useNewRefund } from './links/useNewRefund.js';
import { merchantChoices } from './merchantChoices.js';
import FeeLink from './links/FeeLink.jsx';
import { originalDescription, startValues, subtitle, toDetails } from './transactionForm.js';
import TransactionKind from './TransactionKind.jsx';
import TransactionPreview from './TransactionPreview.jsx';
import { isHiddenLink, isTransfer, transferIds, categoryFor } from './transfer.js';
import TransferFields from './TransferFields.jsx';
import { useTransactionKind } from './useTransactionKind.js';

/** Add a transaction by hand, or edit `transaction`. */
export default function TransactionDialog(props) {
  const { transaction, accounts, categories, onSave, onCancel } = props;
  const { merchants = [], merchantTypes = [], targets = [], onLinked, onOpen } = props;
  const [values, setValues] = useState(() =>
    startValues(transaction, [...accounts, ...targets], todayIso()),
  );
  const noteId = useId();
  // Another profile sent it: only the note and category are yours to change.
  const received = Boolean(transaction?.transfer_received);
  const locked = Boolean(transaction?.imported) || received;
  const set = (name) => (value) => setValues((last) => ({ ...last, [name]: value }));
  const account = accounts.find((each) => each.id === values.account_id);
  const held = account ? currenciesOf(account) : [];
  const picked = held.includes(values.own_currency) ? values.own_currency : account?.currency;
  const currency = transaction?.currency ?? picked;
  const others = [...counterparts(accounts, values.account_id), ...targets];
  const kind = useTransactionKind({ transaction, categories, others, setValues });
  const { refund, transfer } = kind;
  const [payment, setPayment] = useNewRefund(values);
  const addsRefund = !transaction && refund && !transfer;
  const choices = categoryChoices(
    categories,
    transaction,
    values.direction,
    refund,
    // A receiver may file what arrived however they like.
    transfer && !received,
  );
  const chosenOther = transfer && others.find((each) => each.id === values.transfer_account_id);
  const other = otherSide(chosenOther, currency, values.account_id, values.their_currency);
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
        const details = toDetails(values, currency, transaction, transfer, other);
        if (addsRefund && payment) details.payment_id = payment.id;
        if (!transaction && currency !== account?.currency) details.currency = currency;
        await onSave(details);
      }}
    >
      <TransactionPreview
        values={values}
        currency={currency}
        transfer={transfer}
        reason={transaction?.reason}
        review={transaction?.needs_review}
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
          onDirection={(direction) => kind.turn(values, direction, direction === 'in' && refund)}
          onRefund={(isBack) => kind.asRefund(values, isBack)}
          onTransfer={kind.switchTransfer}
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
                label: `${each.name} (${currenciesOf(each).join(', ')})`,
                icon: TYPE_ICONS.get(each.type) ?? 'folder',
              }))}
            />
          </div>
        )}
        {!transaction && held.length > 1 && (
          <SelectField
            label="Currency"
            value={currency}
            onChange={set('own_currency')}
            options={held.map((code) => ({ value: code, label: code }))}
          />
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
            values={values}
            onChoose={sendTo}
            onChange={(changes) => setValues((last) => ({ ...last, ...changes }))}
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
        {props.extra}
        {transaction?.fee_id && <FeeLink {...{ transaction, onOpen }} />}
        {transaction && onLinked && <RefundLink {...{ transaction, refund, onLinked }} />}
        {addsRefund && <NewRefundLink {...{ values, currency, payment }} onPick={setPayment} />}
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
