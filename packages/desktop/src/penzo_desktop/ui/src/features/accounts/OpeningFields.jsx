import DateField from '../../shared/components/DateField/DateField.jsx';
import Field from '../../shared/components/Field/Field.jsx';
import { openingLabel } from './opening.js';

/** What the account held, or a card owed, at the end of a day. Both can be left blank. */
export default function OpeningFields({ type, amount, date, onAmount, onDate }) {
  return (
    <>
      <Field label={openingLabel(type)} inputMode="decimal" value={amount} onChange={onAmount} />
      <DateField label="As of" value={date} onChange={onDate} />
    </>
  );
}
