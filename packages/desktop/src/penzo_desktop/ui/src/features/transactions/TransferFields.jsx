import Field from '../../shared/components/Field/Field.jsx';
import ListSelect from '../../shared/components/ListSelect/ListSelect.jsx';
import { choiceDetails, choiceValue, transferChoices } from './transferChoices.js';

/** Where a transfer went or came from, and what arrived there when its currency differs. */
export default function TransferFields(props) {
  const { moneyIn, accounts, merchants, merchantTypes, merchant, other } = props;
  const { currency, received, onChoose, onReceived } = props;
  return (
    <>
      <div className="tx-required">
        <ListSelect
          label={moneyIn ? 'From' : 'To'}
          searchable
          addable
          placeholder={`Choose where it ${moneyIn ? 'came from' : 'went'}`}
          value={choiceValue(other, merchant)}
          onChoose={(value) => onChoose(choiceDetails(value))}
          options={transferChoices(accounts, merchants, merchantTypes, merchant)}
        />
        {!accounts.some((each) => !each.owner_name) && (
          <p className="muted">Add another account to move money between your own.</p>
        )}
      </div>
      {other && other.currency !== currency && (
        <Field
          label={`Amount in ${other.currency}`}
          inputMode="decimal"
          placeholder="0.00"
          required
          value={received}
          onChange={onReceived}
        />
      )}
    </>
  );
}
