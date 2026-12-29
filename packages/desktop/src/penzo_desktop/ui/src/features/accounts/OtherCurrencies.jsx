import { useAddonActions } from '../../hooks/useAddonActions.js';
import DateField from '../../shared/components/DateField/DateField.jsx';
import Field from '../../shared/components/Field/Field.jsx';
import MultiSelect from '../../shared/components/MultiSelect/MultiSelect.jsx';

/** Which other currencies the account holds, each with an optional opening balance. */
export default function OtherCurrencies(props) {
  const { currencies, currency: main, others: held, setOthers: onChange } = props;
  const allowed = useAddonActions()('currency.options');
  const chosen = held.map((each) => each.currency);
  // Without Pro, those held can be removed but none added.
  const fixed = allowed ? [] : currencies.filter((code) => !chosen.includes(code));
  if (!allowed && !chosen.length) return null;
  const toggle = (code) =>
    onChange(
      chosen.includes(code)
        ? held.filter((each) => each.currency !== code)
        : [...held, { currency: code, amount: '', date: '' }],
    );
  const change = (code, changes) =>
    onChange(held.map((each) => (each.currency === code ? { ...each, ...changes } : each)));
  return (
    <div className="other-currencies">
      <MultiSelect
        label={chosen.length ? `Also holds ${chosen.join(', ')}` : 'Add other currencies'}
        icon="currency-exchange"
        listLabel="Other currencies"
        options={currencies.filter((code) => code !== main).map((code) => [code, code])}
        chosen={chosen}
        fixed={fixed}
        onToggle={toggle}
      />
      {held.map((each) => (
        <div key={each.currency} className="other-currency">
          <Field
            label={`Opening balance in ${each.currency}`}
            inputMode="decimal"
            placeholder="Optional"
            value={each.amount}
            onChange={(amount) => change(each.currency, { amount })}
          />
          <DateField
            label={`${each.currency} balance date`}
            value={each.date}
            onChange={(date) => change(each.currency, { date })}
          />
        </div>
      ))}
    </div>
  );
}
