import { useState } from 'react';
import { updateProfile } from '../../api/profiles/index.js';
import ProfileForm from './ProfileForm.jsx';

/** A member's own profile. */
export default function MyProfile({ profile, avatars, load }) {
  const [saved, setSaved] = useState(false);

  const save = async (details) => {
    setSaved(false);
    await updateProfile(profile.id, details);
    await load();
    setSaved(true);
  };

  return (
    <>
      <ProfileForm profile={profile} avatars={avatars} onSave={save} own />
      {saved && <p role="status">Saved.</p>}
    </>
  );
}
