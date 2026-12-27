import { useContext } from 'react';
import { RevealContext } from '../../shared/privacy.js';
import Field from '../../shared/components/Field/Field.jsx';

/** A collapsed section of optional account numbers. */
export default function DetailsFields({ fields, values, problems, onChange }) {
  const revealed = useContext(RevealContext);
  if (!fields.length) return null;
  return (
    <details className={revealed ? 'account-details' : 'account-details account-details--masked'}>
      <summary>Details</summary>
      <div className="account-fields">
        {fields.map(({ name, label, maxLength }) => (
          <Field
            key={name}
            label={label}
            value={Reflect.get(values, name)}
            onChange={(value) => onChange({ ...values, [name]: value })}
            maxLength={maxLength}
            error={Reflect.get(problems, name) ?? ''}
            autoComplete="off"
          />
        ))}
      </div>
    </details>
  );
}
