import { useContext } from 'react';
import { RevealContext } from '../../shared/privacy.js';
import Accordion from '../../shared/components/Accordion/Accordion.jsx';
import Field from '../../shared/components/Field/Field.jsx';

/** A collapsed section of optional account numbers, followed by any other optional fields. */
export default function DetailsFields({ fields, values, problems, onChange, children }) {
  const revealed = useContext(RevealContext);
  return (
    <Accordion title="Details" className="account-details">
      {/* Only the numbers are masked while details are hidden. */}
      <div className={revealed ? 'account-numbers' : 'account-numbers account-details--masked'}>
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
      {children}
    </Accordion>
  );
}
