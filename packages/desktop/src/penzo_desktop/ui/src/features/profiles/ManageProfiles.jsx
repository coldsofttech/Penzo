import { useState } from 'react';
import {
  archiveProfile,
  createProfile,
  removeProfile,
  resetPassword,
  unarchiveProfile,
  updateProfile,
} from '../../api/profiles/index.js';
import ProfileForm from './ProfileForm.jsx';
import ProfileRow from './ProfileRow.jsx';
import TemporaryPassword from './TemporaryPassword.jsx';

/** The admin's list of every profile. */
export default function ManageProfiles({ data, change, load, taxRegion, adminId }) {
  // null: the list. 'new': adding. Otherwise the profile being edited.
  const [editing, setEditing] = useState(null);
  const [issued, setIssued] = useState(null);

  if (issued) {
    return <TemporaryPassword {...issued} onDone={() => setIssued(null)} />;
  }

  if (editing) {
    const profile = editing === 'new' ? undefined : editing;
    const save = async (details) => {
      if (profile) {
        await updateProfile(profile.id, details);
      } else {
        const added = await createProfile(details);
        setIssued({ name: added.name, password: added.temporary_password });
      }
      await load();
      setEditing(null);
    };
    return (
      <>
        <ProfileForm profile={profile} avatars={data.avatars} taxRegion={taxRegion} onSave={save} />
        <button type="button" onClick={() => setEditing(null)}>
          Cancel
        </button>
      </>
    );
  }

  const reset = (profile) =>
    change(async () => {
      const answer = await resetPassword(profile.id);
      setIssued({ name: profile.name, password: answer.temporary_password });
    });

  return (
    <>
      <h2>Manage profiles</h2>
      <ul className="profile-list">
        {data.profiles.map((profile) => (
          <ProfileRow
            key={profile.id}
            profile={profile}
            isAdmin={profile.id === adminId}
            onEdit={() => setEditing(profile)}
            onReset={() => reset(profile)}
            onArchive={() => change(() => archiveProfile(profile.id))}
            onRestore={() => change(() => unarchiveProfile(profile.id))}
            onRemove={() => change(() => removeProfile(profile.id))}
          />
        ))}
      </ul>
      <button type="button" onClick={() => setEditing('new')}>
        Add a profile
      </button>
    </>
  );
}
