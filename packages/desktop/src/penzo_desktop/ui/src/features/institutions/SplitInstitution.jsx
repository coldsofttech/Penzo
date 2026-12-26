import { useState } from 'react';
import { useAction } from '../../hooks/useAction.js';
import Form from '../../shared/components/Form/Form.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';

/** Replace a custom institution with two others, choosing where its accounts go. */
export default function SplitInstitution({ institution, institutions, onSplit }) {
  const names = institutions.filter((other) => other.name !== institution.name).map((p) => p.name);
  const [first, setFirst] = useState(names[0]);
  const [second, setSecond] = useState(names[1]);
  const [isSecondDefault, setSecondDefault] = useState(false);
  const action = useAction();
  const options = names.map((name) => ({ value: name, label: name }));

  return (
    <Form
      title={`Split ${institution.name}`}
      action={action}
      submitLabel="Split"
      onSubmit={() => onSplit({ into: [first, second], default: isSecondDefault ? second : first })}
    >
      <p>
        {institution.name} is replaced by the two you choose. Add either one first if it is not
        listed. Accounts move to the default, and each owner can change their own.
      </p>
      <SelectField
        label="First bank or company"
        value={first}
        onChange={setFirst}
        options={options}
      />
      <SelectField
        label="Second bank or company"
        value={second}
        onChange={setSecond}
        options={options}
      />
      <SelectField
        label="Move accounts to"
        value={isSecondDefault ? 'second' : 'first'}
        onChange={(value) => setSecondDefault(value === 'second')}
        options={[
          { value: 'first', label: first },
          { value: 'second', label: second },
        ]}
      />
    </Form>
  );
}
