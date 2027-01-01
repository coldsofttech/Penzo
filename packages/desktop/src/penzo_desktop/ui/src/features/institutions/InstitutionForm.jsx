import { useState } from 'react';
import { useAction } from '../../hooks/useAction.js';
import { countryLabel, countryOptions, offeredCountries } from '../../shared/countries.js';
import Field from '../../shared/components/Field/Field.jsx';
import Form from '../../shared/components/Form/Form.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import InstitutionSummary from './InstitutionSummary.jsx';
import { INSTITUTION_KINDS } from './types.js';

/** Add an institution, or view or edit `institution`, beside a preview of its card. */
export default function InstitutionForm(props) {
  const { institution, countries, viewing, onSave, onEdit, onDelete, onCancel } = props;
  const [name, setName] = useState(institution?.name ?? '');
  const [kind, setKind] = useState(institution?.kind ?? INSTITUTION_KINDS[0].value);
  const [country, setCountry] = useState(institution?.country ?? '');
  const action = useAction();
  // A system entry can be offered in several countries, so it is shown as one line of text.
  const system = institution && !institution.custom;
  const offered = system ? offeredCountries(institution).map(countryLabel).join(', ') : '';
  const edit = institution ? `Edit ${institution.name}` : 'Add a bank or company';

  return (
    <Form
      title={viewing ? institution.name : edit}
      action={action}
      onCancel={onCancel}
      submitLabel={
        <>
          <Icon name={institution ? 'check-lg' : 'plus-lg'} />{' '}
          {institution ? 'Save' : 'Add bank or company'}
        </>
      }
      // Viewing never offers Save: null, not undefined, when there is no Edit button either.
      footer={
        viewing
          ? Boolean(institution.custom && onEdit) && (
              <button type="button" className="button-primary" onClick={onEdit}>
                <Icon name="pencil" /> Edit
              </button>
            )
          : undefined
      }
      aside={
        institution &&
        !viewing && (
          <div className="form-aside">
            <button type="button" className="button-destroy" onClick={onDelete}>
              Delete bank or company
            </button>
          </div>
        )
      }
      onSubmit={() => onSave({ name, kind, country: country || null })}
    >
      <div className="account-builder">
        <fieldset className="account-fieldset" disabled={viewing}>
          <div className="account-fields">
            <Field label="Name" value={name} onChange={setName} maxLength={60} required />
            <SelectField label="Kind" value={kind} onChange={setKind} options={INSTITUTION_KINDS} />
            <SelectField
              label="Country"
              value={country}
              onChange={setCountry}
              options={
                system
                  ? [{ value: '', label: offered || 'Everywhere' }]
                  : [{ value: '', label: 'Not set' }, ...countryOptions(countries)]
              }
            />
          </div>
          <figure className="account-preview">
            {!viewing && <figcaption>Preview</figcaption>}
            <div className="account account--bank">
              <InstitutionSummary
                name={name || 'Your bank or company'}
                kind={kind}
                country={country}
                countries={system ? institution.countries : undefined}
                custom={institution?.custom ?? true}
              />
            </div>
          </figure>
        </fieldset>
      </div>
    </Form>
  );
}
