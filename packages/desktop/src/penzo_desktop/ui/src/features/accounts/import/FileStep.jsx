import FilePicker from '../../../shared/components/FilePicker/FilePicker.jsx';
import ProBadge from '../../../shared/components/ProBadge/ProBadge.jsx';
import SelectField from '../../../shared/components/SelectField/SelectField.jsx';
import { currenciesOf } from '../../../shared/currencies.js';
import CurrencyField from './CurrencyField.jsx';
import IconButton from './IconButton.jsx';
import PdfPassword from './PdfPassword.jsx';
import StepActions from './StepActions.jsx';
import YearField from './YearField.jsx';

/** Picks the file and the account it belongs to. */
export default function FileStep({ accounts, flow, queue, onCancel, onNext }) {
  const take = (chosen) => {
    const list = [chosen].flat();
    queue.choose(list);
    flow.chooseFile(list[0]);
  };
  return (
    <form
      className="import-form"
      onSubmit={(event) => {
        event.preventDefault();
        onNext();
      }}
    >
      <div className="import-card">
        <div className="import-card-head">
          <div>
            <h2>Choose your statement</h2>
            <p>Pick the file from your bank, and the account it belongs to.</p>
          </div>
        </div>
        <FilePicker
          label="CSV or PDF statement"
          hint="Drop it here or click to browse. Up to 10 MB."
          accept=".csv,.txt,.pdf,text/csv,application/pdf"
          fileName={flow.file?.name}
          multiple={Boolean(queue.several)}
          onFile={take}
        />
        {queue.several === false && (
          <p className="import-balance">
            Several files at once <ProBadge />
          </p>
        )}
        <div className="import-fields">
          <SelectField
            label="Account"
            value={flow.accountId}
            options={accounts.map((each) => ({
              value: each.id,
              label: `${each.name} (${currenciesOf(each).join(', ')})`,
            }))}
            onChange={flow.setAccountId}
            required
          />
          <CurrencyField accounts={accounts} flow={flow} />
          {flow.sections.length > 0 && (
            <SelectField
              label="Section of the file"
              value={flow.section}
              options={[
                { value: '', label: 'Choose a section' },
                ...flow.sections.map((name) => ({ value: name, label: name })),
              ]}
              onChange={flow.setSection}
              required
            />
          )}
          {flow.yearProblem && <YearField flow={flow} />}
          <PdfPassword pdf={flow.pdf} file={flow.file} accountId={flow.accountId} />
        </div>
      </div>
      <StepActions>
        <button type="button" onClick={onCancel}>
          Cancel
        </button>
        <IconButton
          type="submit"
          icon="arrow-right"
          label="Next"
          className="button-primary"
          disabled={!flow.file || flow.busy}
        />
      </StepActions>
    </form>
  );
}
