import { useState } from 'react';
import { useAction } from '../../hooks/useAction.js';
import { TAX_REGIONS } from '../../shared/regions.js';
import Field from '../../shared/components/Field/Field.jsx';
import Form from '../../shared/components/Form/Form.jsx';
import Icon from '../../shared/components/Icon/Icon.jsx';
import ListSelect from '../../shared/components/ListSelect/ListSelect.jsx';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import { usedAvatars } from '../../shared/components/Avatar/usedAvatars.js';
import AvatarChoice from '../../shared/components/Avatar/AvatarChoice.jsx';
import UpgradePrompt from '../../shared/components/UpgradePrompt/UpgradePrompt.jsx';
import { PROFILE_LIMIT } from '../../shared/components/UpgradePrompt/messages.js';
import DateField from '../../shared/components/DateField/DateField.jsx';
import AgeMismatch, { fittingType } from './AgeMismatch.jsx';
import { useAdulthood } from './useAdulthood.jsx';

const TYPES = [
  { value: 'adult', label: 'Adult (18 or over)' },
  { value: 'junior', label: 'Junior (under 18)' },
];

/**
 * Add a profile, or edit one when `profile` is given. The type of a profile cannot be edited.
 * With `own`, it is the member's own profile: a junior changes only their name and avatar.
 * With `viewing`, nothing can be changed.
 */
export default function ProfileForm(props) {
  const { profile, avatars, room, taxRegion, onSave, own } = props;
  const { viewing, footer, aside, onCancel, profiles = [] } = props;
  const [name, setName] = useState(profile?.name ?? '');
  const [type, setType] = useState(profile?.type ?? (room?.adult === false ? 'junior' : 'adult'));
  const [limited, setLimited] = useState(false);
  const [born, setBorn] = useState(profile?.date_of_birth ?? '');
  const [region, setRegion] = useState(profile?.tax_region ?? taxRegion);
  const used = usedAvatars(profiles, profile?.id);
  // A new profile starts on an avatar nobody has, while there is one.
  const [avatar, setAvatar] = useState(
    () => profile?.avatar ?? avatars.find((choice) => !used.has(choice)) ?? avatars[0],
  );
  const action = useAction();
  const locked = own && profile.type === 'junior';
  const adulthood = useAdulthood({ profile, room, onSave, action });

  const isFree = (value) => Reflect.get(room ?? {}, value) !== false;
  const types = TYPES.map((option) => ({ ...option, pro: !isFree(option.value) }));

  const choose = (next) => {
    setLimited(!isFree(next));
    if (isFree(next)) setType(next);
  };

  const save = () => {
    if (locked) return onSave({ name, avatar });
    const details = { name, avatar, tax_region: region, date_of_birth: born };
    if (profile && !own) return adulthood.save(details);
    // The message under the date of birth already says why.
    if (fittingType(type, born)) return undefined;
    return onSave(own ? details : { ...details, type });
  };

  const edit = profile ? `Edit ${profile.name}` : 'Add a profile';

  return (
    <Form
      title={viewing ? profile.name : edit}
      hideTitle={own}
      action={action}
      submitLabel={
        <>
          <Icon name="check-lg" /> Save
        </>
      }
      onSubmit={save}
      onCancel={onCancel}
      footer={footer}
      aside={aside}
    >
      <div className="account-builder">
        <fieldset className="account-fieldset" disabled={viewing}>
          <div>
            <div className="account-fields">
              <Field label="Name" value={name} onChange={setName} maxLength={60} required />
              {!profile && (
                <ListSelect label="Type" value={type} options={types} onChoose={choose} />
              )}
              <fieldset className="field-group" disabled={locked}>
                <div>
                  <DateField
                    label="Date of birth"
                    hint="Used to apply age rules. Stored encrypted."
                    value={born}
                    onChange={setBorn}
                    required
                  />
                  {/* A grown junior being edited is offered adulthood on Save instead. */}
                  {!(profile?.type === 'junior') && (
                    <AgeMismatch type={type} born={born} onSwitch={profile ? undefined : choose} />
                  )}
                </div>
                <SelectField
                  label="Tax region"
                  value={region}
                  onChange={setRegion}
                  options={TAX_REGIONS}
                />
              </fieldset>
            </div>
            {limited && (
              <UpgradePrompt title={PROFILE_LIMIT.title} onClose={() => setLimited(false)}>
                {PROFILE_LIMIT.text}
              </UpgradePrompt>
            )}
          </div>
          <figure className="account-preview">
            <figcaption>Avatar</figcaption>
            <AvatarChoice avatars={avatars} value={avatar} used={used} onChange={setAvatar} />
          </figure>
        </fieldset>
      </div>
      {adulthood.notice}
    </Form>
  );
}
