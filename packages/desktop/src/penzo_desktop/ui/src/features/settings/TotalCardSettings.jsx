import { useState } from 'react';
import { getTotalCurrencies, setHiddenTotalCurrencies } from '../../api/home/index.js';
import { useAction } from '../../hooks/useAction.js';
import CardHeading from '../../shared/components/CardHeading/CardHeading.jsx';
import ErrorBanner from '../../shared/components/ErrorBanner/ErrorBanner.jsx';
import MultiSelect from '../../shared/components/MultiSelect/MultiSelect.jsx';
import { useAnswer } from '../home/useAnswer.js';

/** The currencies with total cards on the Transactions page. Shown only with Pro. */
export default function TotalCardSettings() {
  const { data } = useAnswer('total-currencies', getTotalCurrencies);
  const [chosen, setChosen] = useState(null);
  const action = useAction();
  if (!data?.available || data.currencies.length === 0) return null;
  const hidden = new Set(chosen ?? data.hidden);
  const shown = data.currencies.filter((currency) => !hidden.has(currency));
  const toggle = (currency) =>
    action.run(async () => {
      const next = new Set(hidden);
      if (!next.delete(currency)) next.add(currency);
      await setHiddenTotalCurrencies([...next]);
      setChosen([...next]);
    });
  return (
    <section className="card" aria-label="Transaction totals">
      <CardHeading
        icon="cash-stack"
        title="Transaction totals"
        help="Currencies with Money in, Money out and Net cards on Transactions, for your profile only."
      />
      {action.error && <ErrorBanner message={action.error} />}
      <div className="setting-rows">
        <div>
          <span>Transaction currencies</span>
          <MultiSelect
            label={shown.length === data.currencies.length ? 'All currencies' : shown.join(', ')}
            icon="currency-exchange"
            aria-label={`Currencies shown: ${shown.join(', ')}`}
            listLabel="Currencies to show"
            options={data.currencies.map((currency) => [currency, currency])}
            chosen={shown}
            // At least one stays shown.
            fixed={shown.length === 1 ? shown : []}
            onToggle={toggle}
          />
        </div>
      </div>
    </section>
  );
}
