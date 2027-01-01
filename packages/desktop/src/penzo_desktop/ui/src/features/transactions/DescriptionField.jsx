import Field from '../../shared/components/Field/Field.jsx';

/** The description, with a statement's own wording and a way back to it once overridden. */
export default function DescriptionField({ value, original, onChange }) {
  const overridden = original !== null && value !== original;
  return (
    <div className="tx-description">
      <Field label="Description" maxLength={500} value={value} onChange={onChange} />
      {overridden && (
        <p className="tx-original">
          <span>Original: {original || 'none'}</span>
          <button type="button" onClick={() => onChange(original)}>
            Restore original
          </button>
        </p>
      )}
    </div>
  );
}
