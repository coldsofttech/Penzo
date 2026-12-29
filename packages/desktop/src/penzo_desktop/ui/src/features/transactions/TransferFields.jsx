import ListSelect from '../../shared/components/ListSelect/ListSelect.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import { choiceDetails, choiceValue, transferChoices } from './transferChoices.js';
import TransferFxFields from './TransferFxFields.jsx';

/** Where a transfer went or came from, with its rate and fee when the currency differs. */
export default function TransferFields(props) {
  const { moneyIn, accounts, merchants, merchantTypes, merchant, other } = props;
  const { currency, values, onChoose, onChange } = props;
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
      {other?.choices?.length > 1 && (
        <SelectField
          label={`${moneyIn ? 'Sent' : 'Received'} in`}
          value={other.currency}
          onChange={(their_currency) => onChange({ their_currency, received: '', rate: '' })}
          options={other.choices.map((code) => ({ value: code, label: code }))}
        />
      )}
      {other && other.currency !== currency && (
        <TransferFxFields {...{ values, currency, other, onChange }} />
      )}
    </>
  );
}
