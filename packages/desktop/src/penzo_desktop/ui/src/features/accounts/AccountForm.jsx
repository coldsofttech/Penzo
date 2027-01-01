import { useState } from 'react';
import { useAction } from '../../hooks/useAction.js';
import Field from '../../shared/components/Field/Field.jsx';
import Form from '../../shared/components/Form/Form.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import UpgradePrompt from '../../shared/components/UpgradePrompt/UpgradePrompt.jsx';
import { ACCOUNT_LIMIT } from '../../shared/components/UpgradePrompt/messages.js';
import { REGION_COUNTRY, countryOptions, offeredIn } from '../../shared/countries.js';
import AccountSummary from './AccountSummary.jsx';
import DetailsFields from './DetailsFields.jsx';
import InstitutionField from './InstitutionField.jsx';
import OpeningFields from './OpeningFields.jsx';
import OtherCurrencies from './OtherCurrencies.jsx';
import { heldChanges, heldText } from './otherCurrencies.js';
import { openingChanges, openingText, preview } from './opening.js';
import TypeSelect from './TypeSelect.jsx';
import ViewActions from './ViewActions.jsx';
import { detailFields, numberChanges, storedNumbers } from './details.js';
import { identifierProblems, withinLimits } from './identifierProblems.js';
import { ACCOUNT_TYPES, COUNTRY_CURRENCY, HELD_TYPES } from './types.js';

/** Builds an account, or edits `account` when given, beside a preview of its card. */
export default function AccountForm(props) {
  const {
    account,
    startType,
    room,
    currencies,
    institutions,
    countries,
    taxRegion,
    mainCurrency = 'GBP',
    rules,
    onSave,
    onCancel,
    onClose,
    onDelete,
    viewing,
    onEdit,
    onReopen,
  } = props;
  // Savings, cash, wallet and other share a limit, so the account's own type is always open.
  const isFree = (value) => value === account?.type || Reflect.get(room, value) !== false;
  const [name, setName] = useState(account?.name ?? '');
  const [institution, setInstitution] = useState(account?.institution ?? '');
  const [type, setType] = useState(
    account?.type ?? startType ?? ACCOUNT_TYPES.find((option) => isFree(option.value))?.value,
  );
  const home = REGION_COUNTRY.get(taxRegion) ?? 'GB';
  const [picked, setCountry] = useState(account?.country ?? home);
  const [currency, setCurrency] = useState(
    account?.currency ?? COUNTRY_CURRENCY.get(picked) ?? mainCurrency,
  );
  const [limited, setLimited] = useState(false);
  const [opening, setOpening] = useState(() => openingText(account));
  const [asOf, setAsOf] = useState(account?.opening_date ?? '');
  const [numbers, setNumbers] = useState(() => storedNumbers(account));
  const [others, setOthers] = useState(() => heldText(account));
  const action = useAction();
  const held = HELD_TYPES.has(type);
  // Only a type that is not held anywhere may leave its country blank.
  const country = picked || (held ? home : '');
  const fields = detailFields(type, country || home);

  // An institution with no country of its own is suggested everywhere.
  const local = institutions.filter((option) => offeredIn(option, country || home));
  // A new account follows its country's currency; an existing one keeps its own.
  const move = (next) => {
    setCountry(next);
    const usual = COUNTRY_CURRENCY.get(next);
    if (!account && usual) setCurrency(usual);
  };

  const choose = (next) => {
    setLimited(!isFree(next));
    if (isFree(next)) setType(next);
  };

  return (
    <Form
      title={viewing ? account.name : account ? `Edit ${account.name}` : 'Add an account'}
      // The page's header already names the account being looked at.
      hideTitle={viewing}
      footer={
        viewing ? <ViewActions account={account} onEdit={onEdit} onReopen={onReopen} /> : undefined
      }
      action={action}
      onCancel={onCancel}
      submitLabel={
        <>
          <i className={account ? 'bi bi-check-lg' : 'bi bi-plus-lg'} aria-hidden="true" />
          {account ? 'Save' : 'Add account'}
        </>
      }
      onSubmit={() =>
        onSave({
          name,
          institution: institution || null,
          type,
          currency,
          country: country || null,
          ...numberChanges(fields, numbers, Boolean(account)),
          ...openingChanges(opening, asOf, type, currency, account),
          other_currencies: heldChanges(others, type, account, currency),
        })
      }
      aside={
        account &&
        !viewing && (
          <div className="form-aside">
            {!account.closed_at && (
              <button type="button" className="button-caution" onClick={onClose}>
                Close account
              </button>
            )}
            <button type="button" className="button-destroy" onClick={onDelete}>
              Delete account
            </button>
          </div>
        )
      }
    >
      <div className="account-builder">
        <fieldset className="account-fieldset" disabled={viewing}>
          <div>
            <div className="account-fields">
              <TypeSelect value={type} isFree={isFree} onChoose={choose} />
              <Field label="Nickname" value={name} onChange={setName} maxLength={60} required />
              <SelectField
                label="Country"
                value={country}
                onChange={move}
                options={[
                  // A saved account always has a country, so only a new one can leave it out.
                  ...(held || account ? [] : [{ value: '', label: 'Use my tax region' }]),
                  ...countryOptions(countries),
                ]}
                required={held}
              />
              <InstitutionField
                label="Held with"
                required={held}
                value={institution}
                institutions={local}
                onChange={setInstitution}
              />
              <SelectField
                label="Currency"
                required
                value={currency}
                onChange={setCurrency}
                options={currencies.map((code) => ({ value: code, label: code }))}
              />
              <OtherCurrencies {...{ currencies, currency, others, setOthers }} />
            </div>
            {limited && (
              <UpgradePrompt title={ACCOUNT_LIMIT.title} onClose={() => setLimited(false)}>
                {ACCOUNT_LIMIT.text}
              </UpgradePrompt>
            )}
          </div>
          <DetailsFields
            fields={fields}
            values={numbers}
            problems={identifierProblems(rules, fields, numbers, type, country || home)}
            onChange={(next) =>
              setNumbers(withinLimits(rules, numbers, next, type, country || home))
            }
          >
            <OpeningFields
              type={type}
              amount={opening}
              date={asOf}
              onAmount={setOpening}
              onDate={setAsOf}
            />
          </DetailsFields>
          <figure className="account-preview">
            {!viewing && <figcaption>Preview</figcaption>}
            <div className="account account--bank">
              <AccountSummary
                name={name || 'Your account'}
                institution={institution}
                type={type}
                currency={currency}
                country={country || home}
                numbers={numbers}
                {...preview(account, opening, asOf, type, currency)}
              />
            </div>
          </figure>
        </fieldset>
      </div>
    </Form>
  );
}
