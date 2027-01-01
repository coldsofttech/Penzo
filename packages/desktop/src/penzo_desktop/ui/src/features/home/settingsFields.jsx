import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import Choice from './Choice.jsx';

/** Which currency a widget shows, or all of them. `codes` are those it can be set to. */
export function CurrencyField({ value, codes, onChange }) {
  const options = [...new Set([value, ...codes])].filter(Boolean);
  return (
    <SelectField
      label="Currency"
      value={value}
      options={[
        { value: '', label: 'Automatic' },
        ...options.map((code) => ({ value: code, label: code })),
      ]}
      onChange={onChange}
    />
  );
}

/** The admin's choice between their own figures and the family's. */
export function ScopeChoice({ label, value, onChange }) {
  return (
    <Choice
      label={label}
      options={[
        ['own', 'Mine'],
        ['family', 'Family'],
      ]}
      value={value}
      onChange={onChange}
    />
  );
}
