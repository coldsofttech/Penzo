import SelectField from '../../../shared/components/SelectField/SelectField.jsx';
import { currenciesOf } from '../../../shared/currencies.js';

/** Which of the account's currencies the statement is in, when it holds several. */
export default function CurrencyField({ accounts, flow }) {
  const account = accounts.find((each) => each.id === flow.accountId);
  const held = account ? currenciesOf(account) : [];
  if (held.length < 2) return null;
  return (
    <SelectField
      label="Statement currency"
      value={flow.currency || account.currency}
      options={held.map((code) => ({ value: code, label: code }))}
      onChange={flow.setCurrency}
      required
    />
  );
}
