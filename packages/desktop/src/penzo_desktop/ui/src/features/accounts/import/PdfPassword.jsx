import Field from '../../../shared/components/Field/Field.jsx';
import SavedPassword from './SavedPassword.jsx';

/** Asks for a locked PDF's password, and whether to keep it for the account. */
export default function PdfPassword({ pdf, file, accountId }) {
  if (!file?.name.toLowerCase().endsWith('.pdf')) return null;
  return (
    <div className="import-password">
      {pdf.problem && (
        <>
          <Field
            label="PDF password"
            type="password"
            hint={pdf.problem}
            value={pdf.value}
            onChange={pdf.setValue}
            maxLength={127}
            autoComplete="off"
            required
          />
          <label className="import-remember">
            <input
              type="checkbox"
              checked={pdf.remember}
              onChange={(event) => pdf.setRemember(event.target.checked)}
            />
            Remember it for this account
          </label>
        </>
      )}
      <SavedPassword key={accountId} accountId={accountId} />
    </div>
  );
}
