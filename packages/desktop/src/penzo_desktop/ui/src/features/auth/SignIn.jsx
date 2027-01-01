import { useState } from 'react';
import SelectField from '../../shared/components/SelectField/SelectField.jsx';
import PasswordStep from './PasswordStep.jsx';
import ProfilePicker from './ProfilePicker.jsx';
import { useSignInProfiles } from './useSignInProfiles.js';

/** Choose who is using Penzo, then give that profile's password. */
export default function SignIn({ families, onSignedIn }) {
  const primary = families.find((family) => family.is_primary) ?? families[0];
  const [familyId, setFamilyId] = useState(primary.id);
  const [chosenId, setChosenId] = useState('');
  const [signingIn, setSigningIn] = useState(false);
  const { profiles, error } = useSignInProfiles(familyId);
  const family = families.find((one) => one.id === familyId);
  const profile = signingIn && profiles.find((one) => one.id === chosenId);

  if (profile) {
    return (
      <>
        <PasswordStep
          familyName={family.name}
          profile={profile}
          onSignedIn={onSignedIn}
          onBack={() => setSigningIn(false)}
        />
      </>
    );
  }

  return (
    <>
      <section className="who" aria-labelledby="who-title">
        <h2 id="who-title">Who&apos;s using Penzo?</h2>
        <SelectField
          label="Family"
          value={familyId}
          onChange={setFamilyId}
          options={families.map((one) => ({ value: one.id, label: one.name }))}
        />
        {error && <p role="alert">{error}</p>}
        <ProfilePicker
          profiles={profiles}
          focusId={chosenId}
          onChoose={(id) => {
            setChosenId(id);
            setSigningIn(true);
          }}
        />
      </section>
    </>
  );
}
