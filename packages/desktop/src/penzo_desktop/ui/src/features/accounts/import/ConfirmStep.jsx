import { useState } from 'react';
import ConfirmDialog from '../../../shared/components/ConfirmDialog/ConfirmDialog.jsx';
import IconButton from './IconButton.jsx';
import ImportResult from './ImportResult.jsx';
import StepActions from './StepActions.jsx';
import { formatMoney, totals } from './review.js';

/** What is about to be imported, then what was. */
export default function ConfirmStep({ flow, account, onBack, onNext, ...on }) {
  const { staged, rows, summary } = flow;
  const [asking, setAsking] = useState(false);
  if (summary) {
    return <ImportResult {...{ summary, account, onNext, ...on }} currency={staged} />;
  }
  const sum = totals(rows, staged.exponent);
  const repeats = rows.filter((row) => row.include && row.duplicate).length;
  const onlyRepeats = repeats === sum.count;
  const save = (options) => {
    setAsking(false);
    flow.save(options);
  };
  const details = [
    ['Account', account.name],
    ['Rows to import', sum.count],
    ['Rows left out', rows.length - sum.count],
    ['Money in', formatMoney(sum.moneyIn, staged), 'money-in'],
    ['Money out', formatMoney(sum.moneyOut, staged), 'money-out'],
  ];
  return (
    <>
      <div className="import-card">
        <div className="import-card-head">
          <div>
            <h2>Ready to import</h2>
            <p>Nothing is saved until you press Import.</p>
          </div>
        </div>
        <dl className="import-confirm">
          {details.map(([label, value, tone]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd className={tone}>{value}</dd>
            </div>
          ))}
        </dl>
      </div>
      <StepActions>
        <IconButton icon="arrow-left" label="Back" onClick={onBack} />
        <button
          type="button"
          className="button-primary"
          disabled={flow.busy}
          onClick={() => (repeats ? setAsking(true) : save())}
        >
          {flow.busy ? 'Importing…' : `Import ${sum.count} transaction(s)`}
        </button>
      </StepActions>
      {asking && (
        <ConfirmDialog
          title="Add rows already saved"
          icon="exclamation-triangle"
          tone="accent"
          confirmLabel={onlyRepeats ? 'Do not import' : 'Skip them'}
          extra={{ label: 'Add them again', onClick: () => save() }}
          onConfirm={() => (onlyRepeats ? setAsking(false) : save({ skipDuplicates: true }))}
          onCancel={() => setAsking(false)}
        >
          <p>
            {repeats} of the {sum.count} chosen row(s) look already saved in {account.name}. Adding
            them again counts them twice.
          </p>
        </ConfirmDialog>
      )}
    </>
  );
}
