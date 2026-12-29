import Accordion from '../../shared/components/Accordion/Accordion.jsx';
import Field from '../../shared/components/Field/Field.jsx';
import { fxView } from './fx.js';

/** The other side's amount, with the fee and rate folded away. Typing the amount or rate fills the other. */
export default function TransferFxFields({ values, currency, other, onChange }) {
  const view = fxView(values, currency, other);
  return (
    <>
      <Field
        label={`Amount in ${other.currency}`}
        inputMode="decimal"
        placeholder="0.00"
        required
        value={view.received}
        onChange={(received) => onChange({ received, rate: '' })}
      />
      <Accordion title="Fee and exchange rate">
        <Field
          label={`Fee in ${view.from} (optional)`}
          hint="Part of the amount sent"
          inputMode="decimal"
          placeholder="0.00"
          value={values.fee}
          onChange={(fee) => onChange({ fee })}
        />
        <Field
          label={`Exchange rate (${view.to} for 1 ${view.from})`}
          hint={view.converted}
          inputMode="decimal"
          value={view.rate}
          onChange={(rate) => onChange({ rate, received: rate ? '' : view.received })}
        />
      </Accordion>
    </>
  );
}
