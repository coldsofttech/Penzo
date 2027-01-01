import { useState } from 'react';
import { updateProfile } from '../../api/profiles/index.js';
import ChangePassword from './ChangePassword.jsx';
import DeleteMyProfile from './DeleteMyProfile.jsx';
import ProfileForm from './ProfileForm.jsx';
import SuccessBanner from '../../shared/components/SuccessBanner/SuccessBanner.jsx';

/** A member's own profile. */
export default function MyProfile({ profile, profiles, avatars, load, admin }) {
  const [saved, setSaved] = useState(false);

  const save = async (details) => {
    setSaved(false);
    await updateProfile(profile.id, details);
    await load();
    setSaved(true);
  };

  return (
    <>
      <SuccessBanner message={saved && 'Profile saved.'} onClose={() => setSaved(false)} />
      <ProfileForm profile={profile} profiles={profiles} avatars={avatars} onSave={save} own />
      <ChangePassword admin={admin} />
      {!admin && profile.type === 'adult' && <DeleteMyProfile profile={profile} />}
    </>
  );
}
