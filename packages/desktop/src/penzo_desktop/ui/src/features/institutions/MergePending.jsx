import { useState } from 'react';
import { useAction } from '../../hooks/useAction.js';
import Form from '../../shared/components/Form/Form.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import InstitutionSummary from './InstitutionSummary.jsx';

/** Points every account using a typed name at a listed bank or company. */
export default function MergePending({ pending, institutions, onMerge, onCancel }) {
  const [into, setInto] = useState('');
  const action = useAction();
  // Only what the whole family can use.
  const listed = institutions.filter((each) => each.shared !== false);
  const target = listed.find((each) => each.name === into);
  const options = [
    { value: '', label: 'Choose a bank or company' },
    ...listed.map(({ name }) => ({ value: name, label: name })),
  ];
  return (
    <Form
      title={`Merge ${pending.name}`}
      action={action}
      submitLabel={
        <>
          <Icon name="sign-merge-right" /> Merge
        </>
      }
      onCancel={onCancel}
      onSubmit={() => onMerge(into)}
    >
      <div className="account-builder">
        <div>
          <p className="muted">
            Every account using {pending.name} will use the one you choose instead.
          </p>
          <SelectField
            label="Merge into"
            value={into}
            onChange={setInto}
            options={options}
            required
          />
        </div>
        <figure className="account-preview">
          <figcaption>{pending.name} will become</figcaption>
          {target ? (
            <div className="account account--bank">
              <InstitutionSummary {...target} />
            </div>
          ) : (
            <p className="preview-empty">Nothing chosen yet</p>
          )}
        </figure>
      </div>
    </Form>
  );
}
